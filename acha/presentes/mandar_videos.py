# Manda pro Telegram privado do Matheus os vídeos da Acha de um dia (lidos da fila pública).
# Uso: python3 mandar_videos.py AAAA-MM-DD. Não imprime segredo (TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID do ambiente).
import json, os, subprocess, sys, tempfile, time, urllib.request
dia = sys.argv[1]
RAW = "https://raw.githubusercontent.com/guidoMath/midia/main/acha/presentes/"
tg, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
if not tg or not chat: print("sem variáveis do Telegram"); sys.exit(1)
def texto(msg):
    subprocess.run(["curl", "-s", "-o", "/dev/null", "--form-string", f"chat_id={chat}", "--form-string", f"text={msg}",
                    f"https://api.telegram.org/bot{tg}/sendMessage"])
fila = json.load(urllib.request.urlopen(RAW + f"fila.json?t={int(time.time())}", timeout=60))
posts = sorted((p for p in fila["posts"] if p["data"] == dia), key=lambda p: p["hora"])
if not posts: texto(f"Acha {dia}: nenhum vídeo na fila ainda."); print("nenhum"); sys.exit(0)
for p in posts:
    arq = os.path.join(tempfile.mkdtemp(), "v.mp4")
    urllib.request.urlretrieve(RAW + p["video"], arq)
    l1 = p["legenda"].splitlines()[0]
    palavra = l1.split()[1] if l1.startswith("Comenta ") else ""
    cap = f"Acha {dia[8:10]}/{dia[5:7]} {p['hora']} · {p['pasta']}" + (f" · quem comentar {palavra}: links.achamundi.com.br/acha/presentes/#{palavra.lower()}" if palavra else "")
    r = subprocess.run(["curl", "-s", "-F", f"chat_id={chat}", "-F", f"video=@{arq}", "--form-string", f"caption={cap}",
                        "-F", "supports_streaming=true", f"https://api.telegram.org/bot{tg}/sendVideo"], capture_output=True, text=True)
    ok = '"ok":true' in r.stdout
    print(p["hora"], p["pasta"], "ok" if ok else "FALHOU")
