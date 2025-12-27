import sqlite3

DB_NAME = "database.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer_text TEXT NOT NULL,
            stars_sum INTEGER DEFAULT 0,
            votes_count INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()


def get_all_sorted_answers(question_text):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM answers WHERE question = ?', (question_text,))
    answers = cursor.fetchall()
    conn.close()

    if not answers:
        return []

    sorted_answers = sorted(answers, key=lambda x: (x['stars_sum'] / x['votes_count'] if x['votes_count'] > 0 else 0),
                            reverse=True)
    return sorted_answers


def add_answer(question, text):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO answers (question, answer_text) VALUES (?, ?)', (question, text))
    conn.commit()
    conn.close()


def rate_answer(answer_id, stars):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('UPDATE answers SET stars_sum = stars_sum + ?, votes_count = votes_count + 1 WHERE id = ?',
                   (stars, answer_id))
    conn.commit()
    conn.close()


def main():
    init_db()
    print("--- Агент вопрос-ответ ---")

    while True:
        question = input("\nВаш вопрос: ").strip().lower()
        if question in ['выход', 'exit', 'quit']:
            break
        if not question:
            continue

        answers_list = get_all_sorted_answers(question)

        if not answers_list:
            print("Я не знаю ответа.")
            new_ans = input("Введите правильный ответ: ").strip()
            if new_ans:
                add_answer(question, new_ans)
                print("Сохранено.")

        else:
            for i, answer in enumerate(answers_list):
                rating = 0.0
                if answer['votes_count'] > 0:
                    rating = round(answer['stars_sum'] / answer['votes_count'], 1)

                print(f"\nВариант {i + 1}: {answer['answer_text']}")
                print(f"(Рейтинг: {rating})")

                try:
                    stars_input = input("Оценка (1-5) или Enter: ")
                    if stars_input.isdigit():
                        stars = int(stars_input)
                        if 1 <= stars <= 5:
                            rate_answer(answer['id'], stars)
                except ValueError:
                    pass

                if i < len(answers_list) - 1:
                    user_choice = input("Показать другой вариант? (да/нет): ").lower()
                    if user_choice not in ['да', 'yes', 'y']:
                        break
                else:
                    print("Больше вариантов нет.")

            add_new = input("Добавить новый вариант? (да/нет): ").lower()
            if add_new in ['да', 'yes', 'y']:
                alt_ans = input("Введите ответ: ").strip()
                if alt_ans:
                    add_answer(question, alt_ans)
                    print("Добавлено.")


if __name__ == "__main__":
    main()