from flask import Flask, request, jsonify
from flask_cors import CORS
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

app = Flask(__name__)
CORS(app) # لتسمح لصفحة الـ HTML بالاتصال بالسيرفر دون مشاكل أمان

@app.route('/analyze', methods=['GET'])
def analyze_match():
    team_name = request.args.get('team')
    if not team_name:
        return jsonify({"error": "Please provide a team name"}), 400

    # إعدادات المتصفح المخفي (Headless Chrome)
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # تمويه السيرفر وكأنه متصفح حقيقي لتفادي الحظر
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        # الدخول إلى رابط البحث المباشر في 1XBET
        url = f"https://1xbet.com/en/line/football?search={team_name}"
        driver.get(url)
        time.sleep(5) # الانتظار ليتم تحميل الصفحة والديناميكية بالكامل

        # كود تجريبي لسحب أسماء الفرق ونسب الأودز من بناء الصفحة (Selecting DOM Elements)
        # ملاحظة: الكلاسات أدناه تقريبية لأن مواقع المراهنات تغير كودها باستمرار
        match_title = driver.find_element(By.CLASS_NAME, "c-events__name").text # اسم المباراة كاملة
        odds_elements = driver.find_elements(By.CLASS_NAME, "c-bets__bet") # عناصر الأودز
        
        w1_odds = odds_elements[0].text if len(odds_elements) > 0 else "N/A"
        w2_odds = odds_elements[2].text if len(odds_elements) > 2 else "N/A"

        driver.quit()

        # حساب توقع ذكي بسيط بناءً على الأودز الأقل (الأقرب للفوز)
        best_bet = "فوز الفريق المستضيف (W1)" if float(w1_odds) < float(w2_odds) else "فوز الفريق الضيف (W2)"
        prob = "75%" if min(float(w1_odds), float(w2_odds)) < 1.7 else "60%"

        return jsonify({
            "match": match_title,
            "odds1": w1_odds,
            "odds2": w2_odds,
            "prediction": best_bet,
            "probability": prob
        })

    except Exception as e:
        driver.quit()
        return jsonify({"error": "المباراة غير جارية الآن أو محجوبة"، "details": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000)
