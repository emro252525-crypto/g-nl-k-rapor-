from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import json
import os
import smtplib

gonderen = os.environ["GMAIL_ADRES"]
sifre = os.environ["GMAIL_SIFRE"]
alici = os.environ["ALICI_MAIL"]

if os.path.exists("gunluk_log.json"):
  with open("gunluk_log.json", "r", encoding="utf-8") as f:
    veri = json.load(f)
else:
  veri = {
      "tarih": datetime.now().strftime("%Y-%m-%d"),
      "masaustu_dosyalar": [],
      "excel_islemleri": [],
      "web_sureleri": {},
      "teams_gorusmeleri": [],
  }


def liste_html(items):
  if not items:
    return "<li><i>Bugün kayıt bulunmadı.</i></li>"
  return "".join(f"<li>{i}</li>" for i in items)


web_satirlar = ""
for sayfa, sn in sorted(
    veri.get("web_sureleri", {}).items(), key=lambda x: x[1], reverse=True
):
  dk = round(sn / 60, 1)
  if dk >= 0.5:
    web_satirlar += f"<tr><td style='padding:6px;border:1px solid #ddd;'>{sayfa}</td><td style='padding:6px;border:1px solid #ddd;'>{dk} dk</td></tr>"
if not web_satirlar:
  web_satirlar = "<tr><td colspan='2' style='padding:6px;border:1px solid #ddd;'><i>Kayıt bulunmadı.</i></td></tr>"

html = f"""
<html>
<body style="font-family: Arial, sans-serif; color: #333; line-height: 1.6;">
  <h2 style="color: #1a73e8; border-bottom: 2px solid #1a73e8; padding-bottom: 8px;">
    Günlük Çalışma ve Aktivite Raporu ({veri.get('tarih')})
  </h2>

  <h3>1. Excel Dosyalarında Yapılan İşlemler</h3>
  <ul>{liste_html(veri.get('excel_islemleri', []))}</ul>

  <h3>2. Masaüstüne Eklenen Dosyalar</h3>
  <ul>{liste_html(veri.get('masaustu_dosyalar', []))}</ul>

  <h3>3. Web Sayfaları ve Geçirilen Süreler</h3>
  <table style="border-collapse: collapse; width: 100%; max-width: 650px;">
    <tr style="background-color: #f2f2f2;">
      <th style="padding:8px;border:1px solid #ddd;text-align:left;">Web Sayfası / Sekme</th>
      <th style="padding:8px;border:1px solid #ddd;text-align:left;">Süre</th>
    </tr>
    {web_satirlar}
  </table>

  <h3>4. Microsoft Teams Görüşmeleri</h3>
  <ul>{liste_html(veri.get('teams_gorusmeleri', []))}</ul>

  <p style="font-size: 12px; color: #777; margin-top: 25px;">
    Bu rapor otomatik izleme ve bulut raporlama sistemi tarafından saat 18:00 itibarıyla oluşturulmuştur.
  </p>
</body>
</html>
"""

msg = MIMEMultipart("alternative")
msg["Subject"] = f"Günlük Çalışma Raporu - {veri.get('tarih')}"
msg["From"] = gonderen
msg["To"] = alici
msg.attach(MIMEText(html, "html"))

with smtplib.SMTP_SSL("smtp." + "gmail.com", 465) as server:

  server.login(gonderen, sifre)
  server.sendmail(gonderen, alici, msg.as_string())

print("Rapor başarıyla gönderildi!")

