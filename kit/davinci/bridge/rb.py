# Talk to resolve_mcp_bridge.lua (davinci-resolve-lua-mcp protocol v1) from any shell on the user's PC.
# rb.py status            -> session record + ping
# rb.py run script.lua    -> run a Lua chunk inside Resolve, print the JSON answer
import json, os, re, sys, time, uuid

STATE = os.path.join(os.path.expanduser("~"), ".davinci-resolve-lua-mcp")
PREFS = os.path.join(os.environ.get("RB_PREFS_DIR") or os.path.join(
    os.environ.get("APPDATA", ""), "Blackmagic Design", "DaVinci Resolve", "Support", "Fusion", "Profiles"),
    "Default", "Fusion.prefs")
REQ = os.path.join(STATE, "next.lua")


def last(key):
    with open(PREFS, encoding="utf-8", errors="replace") as f:
        m = re.findall(r'\b%s = "([^"\r\n]*)"' % key, f.read())
    return m[-1] if m else ""


def session():
    h = last("RLBSession")
    return json.loads(bytes.fromhex(h).decode("utf-8", "replace")) if h else None


def retry(fn):
    for i in range(40):
        try:
            return fn()
        except PermissionError:   # the bridge has next.lua open for a moment
            if i == 39:
                raise
            time.sleep(0.05)


def request(op, sess, code=None, timeout=30):
    rid = uuid.uuid4().hex
    eq = "=="
    while code and "]%s]" % eq in code:
        eq += "="
    body = 'return {\n  v = 1,\n  id = "%s",\n  session = "%s",\n  op = "%s",\n  ts = %d,\n  max_kb = 192,\n' % (
        rid, sess, op, int(time.time()))
    if code is not None:
        body += "  code = [%s[\n%s]%s],\n" % (eq, code, eq)
    with open(REQ + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(body + "}\n")
    retry(lambda: os.replace(REQ + ".tmp", REQ))
    end = time.time() + timeout
    try:
        while time.time() < end:
            time.sleep(0.05)
            try:
                r = last("RLBResp")
            except OSError:
                continue
            if r.startswith(rid + ":"):
                try:
                    return json.loads(bytes.fromhex(r.split(":", 1)[1]).decode("utf-8", "replace"))
                except ValueError:
                    continue   # caught the file half written
        return {"ok": False, "error": "no_reply"}
    finally:
        try:
            retry(lambda: os.path.exists(REQ) and os.remove(REQ))
        except OSError:
            pass


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    s = session()
    if not s:
        print(json.dumps({"ok": False, "error": "bridge never started"}))
        return 2
    if os.path.exists(os.path.join(STATE, "lock")):
        time.sleep(1)
        if os.path.exists(os.path.join(STATE, "lock")):
            print(json.dumps({"ok": False, "error": "lock held by another Claude"}))
            return 3
    if sys.argv[1] == "status":
        r = {"session": s, "ping": request("ping", "*", timeout=5)}
    else:
        with open(sys.argv[2], encoding="utf-8") as f:
            r = request("run", s["session"], f.read(), timeout=float(sys.argv[3]) if len(sys.argv) > 3 else 60)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


sys.exit(main())
