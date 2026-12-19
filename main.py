from models import Deck, Question, QuizSession
from storage import (
    load_decks,
    load_progress,
    record_player_result,
    save_progress,
)

LETTERS = ["A", "B", "C", "D"]


def ask_question(question: Question, index: int, total: int) -> str:
    print(f"\nQ{index}/{total}: {question.text}")
    if question.is_multiple_choice and question.choices:
        for i, choice in enumerate(question.choices[: len(LETTERS)]):
            print(f"  {LETTERS[i]}) {choice}")
        return input("Your answer (A/B/C/D): ").strip()
    return input("Your answer: ").strip()


def choose_deck(decks: dict[str, Deck], current_deck_id: str | None) -> str | None:
    if not decks:
        print("No decks found in decks.json.")
        return current_deck_id

    deck_ids = list(decks.keys())
    print("\nAvailable Decks:")
    for i, deck_id in enumerate(deck_ids, start=1):
        marker = " (selected)" if deck_id == current_deck_id else ""
        deck = decks[deck_id]
        print(f"  {i}. {deck.title} [{deck_id}] - {len(deck.questions)} questions{marker}")

    choice = input("Pick a deck number (or Enter to cancel): ").strip()
    if not choice:
        return current_deck_id

    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(deck_ids):
            selected = deck_ids[idx]
            print(f"Selected deck: {decks[selected].title}")
            return selected

    print("Invalid selection.")
    return current_deck_id


def play_deck(deck: Deck, player_name: str, progress: dict) -> None:
    if not deck.questions:
        print("This deck has no questions.")
        return

    session = QuizSession(deck)
    total = len(session.questions)

    for idx, question in enumerate(session.questions, start=1):
        user_answer = ask_question(question, idx, total)
        if session.record_answer(question, user_answer):
            print("Correct!")
        else:
            print(f"Incorrect. Expected: {question.answer}")

    result = session.finish()
    print(f"\nRound complete! Score: {result['score']}/{result['total']}")

    record_player_result(progress, player_name, result)
    save_progress(progress)
    print("Progress saved to progress.json.")


def view_stats(player_name: str, progress: dict, decks: dict[str, Deck]) -> None:
    player_decks = progress.get(player_name, {}).get("decks", {})
    print(f"\nStats for {player_name}:")
    if not player_decks:
        print("  No attempts recorded yet.")
        return

    for deck_id, stats in player_decks.items():
        title = decks[deck_id].title if deck_id in decks else deck_id
        attempts = stats.get("attempts", 0)
        best_score = stats.get("best_score", 0)
        best_total = stats.get("best_total", 0)
        print(f"  - {title}: {attempts} attempt(s), best score {best_score}/{best_total}")


def main() -> None:
    decks = load_decks()
    progress = load_progress()

    player_name = ""
    while not player_name:
        player_name = input("Enter your player name: ").strip()

    deck_ids = list(decks.keys())
    selected_deck_id = deck_ids[0] if deck_ids else None

    while True:
        current_title = decks[selected_deck_id].title if selected_deck_id else "None"
        print(f"\n=== Main Menu (Player: {player_name} | Deck: {current_title}) ===")
        print("1. Choose deck")
        print("2. Play")
        print("3. View my stats")
        print("4. Quit")

        choice = input("Choose an option (1-4): ").strip()
        if choice == "1":
            selected_deck_id = choose_deck(decks, selected_deck_id)
        elif choice == "2":
            if selected_deck_id and selected_deck_id in decks:
                play_deck(decks[selected_deck_id], player_name, progress)
            else:
                print("Please choose a valid deck first.")
        elif choice == "3":
            view_stats(player_name, progress, decks)
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()