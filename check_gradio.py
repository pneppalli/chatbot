import urllib.request, sys

try:
    html = urllib.request.urlopen("http://127.0.0.1:7860", timeout=5).read().decode("utf-8", "ignore")
    has_model = 'Model' in html
    has_gpt = 'gpt-3.5-turbo' in html
    print("HAS_Model" if has_model else "NO_Model")
    print("HAS_gpt" if has_gpt else "NO_gpt")
    if has_model:
        idx = html.find("Model")
        print("SNIPPET...", html[max(0, idx - 80): idx + 120])
    else:
        idx2 = html.find('dropdown')
        print("DROP_INDEX", idx2)
except Exception as e:
    print("ERROR", repr(e))
    sys.exit(1)
