from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def category_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Кино", callback_data="cat:movie")],
            [InlineKeyboardButton(text="Музыка", callback_data="cat:music")],
        ]
    )


def answer_keyboard(question_id: str, options: list[str]) -> InlineKeyboardMarkup:
    letters = ["A", "B", "C", "D"]
    rows = []
    for idx, option in enumerate(options):
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{letters[idx]}) {option}",
                    callback_data=f"ans:{question_id}:{idx}",
                )
            ]
        )

    return InlineKeyboardMarkup(inline_keyboard=rows)


def play_again_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Сыграть снова", callback_data="play_again")],
        ]
    )
