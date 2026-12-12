import random


def load_questions(path):
    questions = []

    with open(path, "r", encoding="utf-8") as file:
        for line_num, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line:
                continue

            if "|" not in line:
                print(f"Warning: Skipping malformed line {line_num} (missing '|'): {line}")
                continue

            question_text, answer_part = line.split("|", 1)
            question_text = question_text.strip()
            accepted_answers = [
                ans.strip().lower()
                for ans in answer_part.split(",")
                if ans.strip()
            ]

            if not question_text or not accepted_answers:
                print(f"Warning: Skipping incomplete line {line_num}: {line}")
                continue

            questions.append({
                "question": question_text,
                "answers": accepted_answers,
                "display_answer": answer_part.strip(),
            })

    return questions


def ask_question(q):
    print(f"\n{q['question']}")
    user_answer = input("Your answer: ").strip().lower()
    return user_answer in q["answers"]


def play_round(all_questions):
    pool = all_questions.copy()
    random.shuffle(pool)

    while True:
        try:
            num_questions = int(
                input(f"How many questions do you want to answer (1-{len(pool)})? ").strip()
            )
            if 1 <= num_questions <= len(pool):
                break
            print(f"Please enter a number between 1 and {len(pool)}.")
        except ValueError:
            print("Please enter a valid number.")

    selected = pool[:num_questions]
    score = 0
    wrong_items = []

    for q in selected:
        if ask_question(q):
            print("Correct!")
            score += 1
        else:
            print(f"Wrong! Correct answer: {q['display_answer']}")
            wrong_items.append(q)

    percentage = (score / num_questions) * 100
    print(f"\nYour Score: {score}/{num_questions} ({percentage:.1f}%)")

    if wrong_items:
        print("\nQuestions you got wrong:")
        for item in wrong_items:
            print(f"- {item['question']} -> Correct answer: {item['display_answer']}")


def main():
    questions = load_questions("questions.txt")
    if not questions:
        print("No valid questions found in questions.txt.")
        return

    while True:
        play_round(questions)
        play_again = input("\nPlay again? (y/n): ").strip().lower()
        if play_again != "y":
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()