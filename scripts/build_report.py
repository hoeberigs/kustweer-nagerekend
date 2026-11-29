import sys
import json

tpl, data, out = sys.argv[1], sys.argv[2], sys.argv[3]
html = open(tpl, encoding="utf-8").read()
payload = json.dumps(json.load(open(data, encoding="utf-8")), ensure_ascii=False).replace("</", "<\\/")
open(out, "w", encoding="utf-8").write(html.replace("__DATA__", payload))
