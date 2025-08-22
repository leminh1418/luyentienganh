from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import numpy as np
import pandas as pd
from sklearn.svm import SVC
from datetime import datetime
import speech_recognition as sr
import os
import requests

# -------------------- Khởi tạo ứng dụng Flask --------------------
app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Dùng để lưu trữ thông tin tạm thời

# -------------------- Hàm hỗ trợ (Utilities) --------------------

def calculate_numerology_number(dob_str):
    """Tính con số chủ đạo từ ngày sinh."""
    try:
        dob = datetime.strptime(dob_str, '%Y-%m-%d')
        total = sum(int(digit) for digit in dob.strftime('%d%m%Y'))
        while total > 9 and total not in [11, 22, 33]:
            total = sum(int(digit) for digit in str(total))
        return total
    except ValueError:
        return None

def get_learning_style(number):
    """Phân tích phong cách học dựa trên con số chủ đạo (dành cho trẻ 5-15 tuổi)."""
    styles = {
        1: "Phong cách học của con là trực tiếp, mạnh mẽ. Hãy tập trung vào các hoạt động thuyết trình, kể chuyện.",
        2: "Con thích làm việc nhóm, giao tiếp. Hãy tìm các bài học có tính đối thoại, hợp tác.",
        3: "Con có tư duy sáng tạo, thích thể hiện. Các bài học qua trò chơi, âm nhạc sẽ phù hợp.",
        4: "Con học tốt nhất khi có lộ trình rõ ràng, logic. Lộ trình học của con sẽ được cấu trúc chi tiết.",
        5: "Con yêu thích khám phá, phiêu lưu. Hãy thử các bài học qua video, truyện tranh.",
        6: "Con thích quan tâm, giúp đỡ người khác. Các bài học qua kịch, đóng vai sẽ giúp con phát triển.",
        7: "Con thích suy ngẫm, khám phá sâu. Các bài học với câu đố, thử thách sẽ kích thích con.",
        8: "Con có tố chất lãnh đạo, thích chinh phục. Hãy để con tham gia các cuộc thi, thử thách.",
        9: "Con có trái tim nhân ái. Hãy học qua các câu chuyện có ý nghĩa nhân văn.",
        11: "Con có trực giác nhạy bén, thiên phú. Hãy để con học qua cảm nhận, tưởng tượng.",
        22: "Con có hoài bão lớn. Các bài học có mục tiêu rõ ràng sẽ thu hút con."
    }
    return styles.get(number, "Phong cách học của con sẽ được cá nhân hóa.")

def create_and_train_model():
    """Tạo mô hình đánh giá trình độ (ví dụ đơn giản)."""
    data = {'correct_answers': [1, 2, 3, 4, 5, 6, 7, 8],
            'level': [0, 0, 1, 1, 2, 2, 3, 3]} # 0=A1, 1=A2, 2=B1, 3=B2
    df = pd.DataFrame(data)
    X = df[['correct_answers']]
    y = df['level']
    model = SVC(kernel='linear')
    model.fit(X, y)
    return model

def get_recommended_words(level):
    """Đề xuất từ vựng phù hợp với độ tuổi và trình độ."""
    vocabulary = {
        0: ['cat', 'dog', 'hello', 'apple', 'sun'],        # A1: Dành cho bé 5-7 tuổi
        1: ['develop', 'explore', 'create', 'book', 'play'], # A2: Dành cho bé 8-10 tuổi
        2: ['analyze', 'evaluate', 'synthesis', 'friend', 'school'], # B1: Dành cho bé 11-13 tuổi
        3: ['critical', 'perspective', 'discover', 'knowledge', 'science'] # B2: Dành cho bé 14-15 tuổi
    }
    return vocabulary.get(level, [])

def send_zalo_message(phone_number, message):
    """
    Giả lập chức năng gửi tin nhắn Zalo.
    Lưu ý: Zalo không cung cấp API miễn phí để gửi tin nhắn cá nhân.
    Để sử dụng thực tế, bạn cần đăng ký với đối tác của Zalo như FPT.AI, v.v.
    Đoạn code này chỉ là placeholder và sẽ không hoạt động.
    """
    print(f"Gửi tin nhắn Zalo đến số {phone_number}: {message}")
    # Đây là nơi bạn sẽ thêm code gọi API thực tế nếu có.
    return True

# -------------------- Mô hình và Dữ liệu --------------------
model = create_and_train_model()
QUESTIONS = [
    {"question": "How old are you?", "answer": "I am"},
    {"question": "What is your favorite animal?", "answer": "cat"},
    {"question": "What's the weather like today?", "answer": "sunny"},
    {"question": "Where do you live?", "answer": "I live"},
    {"question": "What is 2 + 2?", "answer": "four"},
    {"question": "What's your name?", "answer": "name is"},
    {"question": "Can you speak English?", "answer": "I can"},
    {"question": "What color is a banana?", "answer": "yellow"},
]

# -------------------- Routes (Các trang web) --------------------

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/start_test', methods=['POST'])
def start_test():
    session['dob'] = request.form.get('dob')
    session['phone'] = request.form.get('phone')
    return render_template('test.html', questions=QUESTIONS)

@app.route('/submit_test', methods=['POST'])
def submit_test():
    score = 0
    for i, q in enumerate(QUESTIONS):
        user_answer = request.form.get(f'question_{i}').lower()
        if q['answer'] in user_answer:
            score += 1
    
    # Dự đoán trình độ dựa trên điểm số
    user_score = np.array([score]).reshape(-1, 1)
    predicted_level = int(model.predict(user_score)[0])
    
    # Kết hợp Thần số học
    numerology_number = calculate_numerology_number(session.get('dob'))
    learning_style = get_learning_style(numerology_number)
    
    # Lấy từ vựng
    user_vocabulary = get_recommended_words(predicted_level)
    
    # Gửi tin nhắn Zalo
    level_map = {0: 'A1', 1: 'A2', 2: 'B1', 3: 'B2'}
    message = f"🎉 Chúc mừng con đã hoàn thành bài test! \n\nKết quả bài test của con: {score}/{len(QUESTIONS)}. Trình độ dự đoán: {level_map[predicted_level]}.\n\nĐây là phong cách học được gợi ý cho con: {learning_style}"
    send_zalo_message(session.get('phone'), message)
    
    session['user_vocabulary'] = user_vocabulary
    session['score'] = score
    session['level'] = predicted_level
    session['learning_style'] = learning_style
    
    return redirect(url_for('show_results'))

@app.route('/results')
def show_results():
    level_map = {0: 'A1', 1: 'A2', 2: 'B1', 3: 'B2'}
    return render_template('results.html', 
                            score=session.get('score'), 
                            level=level_map[session.get('level')], 
                            words=session.get('user_vocabulary'),
                            learning_style=session.get('learning_style'))

@app.route('/pronunciation/<word>')
def pronunciation_page(word):
    return render_template('pronunciation.html', word=word)

@app.route('/check_pronunciation', methods=['POST'])
def check_pronunciation():
    audio_file = request.files['audio_file']
    r = sr.Recognizer()
    
    try:
        # Lưu file âm thanh tạm thời
        audio_path = "temp_audio.wav"
        audio_file.save(audio_path)
        with sr.AudioFile(audio_path) as source:
            audio_data = r.record(source)
        user_pronunciation = r.recognize_google(audio_data, language="en-US")
        os.remove(audio_path)

        word_to_check = request.form['word']
        
        if user_pronunciation.lower() == word_to_check.lower():
            message = "🌟 Con làm rất tốt! Phát âm của con rất chuẩn."
        else:
            message = f"Ồ, có vẻ con đã nói '{user_pronunciation}'. Hãy thử lại nhé! 😊"
    
    except sr.UnknownValueError:
        message = "😔 Cô/thầy không nghe rõ con nói gì. Con nói lại nhé!"
    except Exception as e:
        message = f"Đã xảy ra lỗi: {e}"
    
    return jsonify({'message': message})

# -------------------- Chạy ứng dụng --------------------
if __name__ == '__main__':
    app.run(debug=True)