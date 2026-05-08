"""
╔═══════════════════════════════════════════╗
║          TERMINAL PING PONG               ║
║    Windows Curses | Python 3.12           ║
╚═══════════════════════════════════════════╝
CONTROLS:
  W / S       → MOVE THE YOUR RACKET UP AND DOWN
  P           → PAUSE / CONTINUE THE GAME
  Q / ESC     → BACK TO MAIN MENU / EXIT
"""

import curses
import random
import math
import time

# ─── COLORS ───────────────────────────────────────────────
COLOR_TITLE   = 1   # HEADER
COLOR_BORDER  = 2   # BORDER
COLOR_BALL    = 3   # BALL
COLOR_PADDLE  = 4   # RACKET
COLOR_SCORE   = 5   # SCORE
COLOR_MENU    = 6   # MENU
COLOR_SEL     = 7   # SELECTED
COLOR_AI      = 8   # AI RACKET
COLOR_HUD     = 9   # HUD
COLOR_WIN     = 10  # WINNING
COLOR_PAUSE   = 11  # PAUSE
COLOR_DIM     = 12  # MUTED


# ─── DIFFICULTY SETTINGS ──────────────────────────────────────────────────────────
DIFFICULTIES = {
    "EASY":   {"ai_speed": 0.45, "ball_speed": 0.6,  "ai_error": 3.5,  "score_limit": 5},
    "MEDIUM":    {"ai_speed": 0.65, "ball_speed": 0.85, "ai_error": 1.8,  "score_limit": 7},
    "HARD":     {"ai_speed": 0.82, "ball_speed": 1.05, "ai_error": 0.9,  "score_limit": 7},
    "EXPERT":   {"ai_speed": 0.95, "ball_speed": 1.30, "ai_error": 0.2,  "score_limit": 10},
}
DIFF_NAMES = list(DIFFICULTIES.keys())

PADDLE_LEN = 5      # RACKET HEIGHT
SCORE_LIMIT_DEFAULT = 7


# ══════════════════════════════════════════════════════════════════════════════
class Ball:
    def __init__(self, cx, cy, speed=1.0):
        self.x = float(cx)
        self.y = float(cy)
        self.speed = speed
        # START WITH RANDOM DEGREE (±30° between 150°/210° is restricted)
        angle = random.uniform(30, 60)
        if random.random() < 0.5:
            angle = 180 - angle
        angle_rad = math.radians(angle)
        if random.random() < 0.5:
            angle_rad = -angle_rad
        self.vx = math.cos(angle_rad) * speed * 2.0   # x two times speed (terminal frame rate)
        self.vy = math.sin(angle_rad) * speed

    def reset(self, cx, cy):
        self.__init__(cx, cy, self.speed)

    def move(self):
        self.x += self.vx
        self.y += self.vy

    def speed_up(self, factor=1.05):
        self.vx *= factor
        self.vy *= factor
        max_vx = 8.0
        max_vy = 4.0
        self.vx = max(min(self.vx,  max_vx), -max_vx)
        self.vy = max(min(self.vy,  max_vy), -max_vy)


# ══════════════════════════════════════════════════════════════════════════════
class Paddle:
    def __init__(self, x, cy, length=PADDLE_LEN):
        self.x = x
        self.y = float(cy - length // 2)
        self.length = length

    @property
    def top(self):    return int(self.y)
    @property
    def bottom(self): return int(self.y) + self.length - 1

    def move_up(self, top_bound=1):
        if self.y > top_bound:
            self.y -= 1.0

    def move_down(self, bottom_bound):
        if self.y + self.length < bottom_bound:
            self.y += 1.0

    def move_toward(self, target_y, speed, top_bound, bottom_bound):
        """SMOOTHING"""
        center = self.y + self.length / 2
        diff = target_y - center
        move = min(abs(diff), speed) * (1 if diff > 0 else -1)
        self.y += move
        self.y = max(top_bound, min(self.y, bottom_bound - self.length))

    def center(self):
        return self.y + self.length / 2


# ══════════════════════════════════════════════════════════════════════════════
def init_colors():
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(COLOR_TITLE,   curses.COLOR_YELLOW,  -1)
    curses.init_pair(COLOR_BORDER,  curses.COLOR_CYAN,    -1)
    curses.init_pair(COLOR_BALL,    curses.COLOR_RED,     -1)
    curses.init_pair(COLOR_PADDLE,  curses.COLOR_GREEN,   -1)
    curses.init_pair(COLOR_SCORE,   curses.COLOR_WHITE,   -1)
    curses.init_pair(COLOR_MENU,    curses.COLOR_WHITE,   -1)
    curses.init_pair(COLOR_SEL,     curses.COLOR_BLACK,   curses.COLOR_CYAN)
    curses.init_pair(COLOR_AI,      curses.COLOR_MAGENTA, -1)
    curses.init_pair(COLOR_HUD,     curses.COLOR_YELLOW,  -1)
    curses.init_pair(COLOR_WIN,     curses.COLOR_YELLOW,  -1)
    curses.init_pair(COLOR_PAUSE,   curses.COLOR_WHITE,   -1)
    curses.init_pair(COLOR_DIM,     curses.COLOR_WHITE,   -1)


def safe_addstr(win, y, x, text, attr=0):
    """CHECK THE SAFE AREA FOR PRINTING"""
    h, w = win.getmaxyx()
    if y < 0 or y >= h or x < 0:
        return
    if x + len(text) > w:
        text = text[:w - x]
    if not text:
        return
    try:
        win.addstr(y, x, text, attr)
    except curses.error:
        pass


def center_text(win, y, text, attr=0):
    _, w = win.getmaxyx()
    x = max(0, (w - len(text)) // 2)
    safe_addstr(win, y, x, text, attr)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN MENU
# ══════════════════════════════════════════════════════════════════════════════
LOGO = [
    r" ____  ___ _   _  ____   ____   ___  _   _  ____ ",
    r"|  _ \|_ _| \ | |/ ___| |  _ \ / _ \| \ | |/ ___|",
    r"| |_) || ||  \| | |  _  | |_) | | | |  \| | |  _ ",
    r"|  __/ | || |\  | |_| | |  __/| |_| | |\  | |_| |",
    r"|_|   |___|_| \_|\____| |_|    \___/|_| \_|\____|",
]

def draw_main_menu(stdscr, selected, diff_idx):
    stdscr.erase()
    h, w = stdscr.getmaxyx()

    # LOGO
    logo_start = 2
    for i, line in enumerate(LOGO):
        center_text(stdscr, logo_start + i, line,
                    curses.color_pair(COLOR_TITLE) | curses.A_BOLD)

    # BOTTOM LINE
    center_text(stdscr, logo_start + len(LOGO), "─" * min(52, w - 4),
                curses.color_pair(COLOR_BORDER))

    # DIFFICULTY SELECTION
    diff_y = logo_start + len(LOGO) + 2
    diff_label = f"  Difficulty: [ ◄  {DIFF_NAMES[diff_idx]}  ► ]  "
    center_text(stdscr, diff_y, diff_label,
                curses.color_pair(COLOR_HUD) | curses.A_BOLD)

    diff_info = DIFFICULTIES[DIFF_NAMES[diff_idx]]
    info_str = f"Win Condition: {diff_info['score_limit']} score"
    center_text(stdscr, diff_y + 1, info_str,
                curses.color_pair(COLOR_DIM))

    # MENU OPTIONS
    options = ["  ▶ Start the game  ", "   ℹ  How To Play   ", "       ✕ Exit       "]
    menu_start = diff_y + 3
    for i, opt in enumerate(options):
        attr = (curses.color_pair(COLOR_SEL) | curses.A_BOLD
                if i == selected
                else curses.color_pair(COLOR_MENU))
        center_text(stdscr, menu_start + i * 2, opt, attr)

    # BOTTOM INFO
    center_text(stdscr, h - 2,
                "W/S: Movement  |  ←/→: Difficulty  |  Enter: Select  |  Q: Exit",
                curses.color_pair(COLOR_DIM))
    stdscr.refresh()


def main_menu(stdscr):
    selected = 0
    diff_idx = 1  # DEFAULT: MEDIUM
    while True:
        draw_main_menu(stdscr, selected, diff_idx)
        key = stdscr.getch()
        if key in (curses.KEY_UP, ord('w'), ord('W')):
            selected = (selected - 1) % 3
        elif key in (curses.KEY_DOWN, ord('s'), ord('S')):
            selected = (selected + 1) % 3
        elif key in (curses.KEY_LEFT,):
            diff_idx = (diff_idx - 1) % len(DIFF_NAMES)
        elif key in (curses.KEY_RIGHT,):
            diff_idx = (diff_idx + 1) % len(DIFF_NAMES)
        elif key in (curses.KEY_ENTER, 10, 13):
            if selected == 0:
                return "play", DIFF_NAMES[diff_idx]
            elif selected == 1:
                return "help", None
            elif selected == 2:
                return "quit", None
        elif key in (ord('q'), ord('Q'), 27):
            return "quit", None


# ══════════════════════════════════════════════════════════════════════════════
#  HOW TO PLAY SCREEN
# ══════════════════════════════════════════════════════════════════════════════
def help_screen(stdscr):
    stdscr.erase()
    h, w = stdscr.getmaxyx()
    lines = [
        ("HOW TO PLAY", COLOR_TITLE, curses.A_BOLD),
        ("", 0, 0),
        ("── Controls ─────────────────────────────", COLOR_BORDER, curses.A_BOLD),
        ("  W         →  Move the racket up        ",    COLOR_MENU, 0),
        ("  S         →  Move the racket down      ",     COLOR_MENU, 0),
        ("  P         →  Pause / Continue the game ", COLOR_MENU, 0),
        ("  Q / ESC   →  Return the main menu      ",            COLOR_MENU, 0),
        ("", 0, 0),
        ("── Difficulty ───────────────────────────", COLOR_BORDER, curses.A_BOLD),
        ("  Easy  →  Slow AI, makes mistakes       ",       COLOR_MENU, 0),
        ("  Medium   →  Balanced AI                ",                    COLOR_MENU, 0),
        ("  Hard    →  Fast AI, minimum mistakes   ",             COLOR_MENU, 0),
        ("  Expert  →  PERFECT AI!                 ",        COLOR_AI,   curses.A_BOLD),
        ("", 0, 0),
        ("[ Press any key → Return to main menu ]  ",   COLOR_HUD,  curses.A_BOLD),
    ]
    start_y = max(1, (h - len(lines)) // 2)
    for i, (text, col, attr) in enumerate(lines):
        a = curses.color_pair(col) | attr if col else 0
        center_text(stdscr, start_y + i, text, a)
    stdscr.refresh()
    stdscr.getch()


# ══════════════════════════════════════════════════════════════════════════════
#  GAME AREA
# ══════════════════════════════════════════════════════════════════════════════
def draw_court(win, h, w):
    """BORDER + CENTER LINE"""
    border_attr = curses.color_pair(COLOR_BORDER) | curses.A_BOLD
    # TOP/BOTTOM
    for x in range(w):
        safe_addstr(win, 0,   x, "═", border_attr)
        safe_addstr(win, h-1, x, "═", border_attr)
    # ROUNDS
    safe_addstr(win, 0,   0,   "╔", border_attr)
    safe_addstr(win, 0,   w-1, "╗", border_attr)
    safe_addstr(win, h-1, 0,   "╚", border_attr)
    safe_addstr(win, h-1, w-1, "╝", border_attr)
    # MIDDLE PASS LINE
    mid_x = w // 2
    for y in range(1, h - 1):
        ch = "┊" if y % 2 == 0 else " "
        safe_addstr(win, y, mid_x, ch, curses.color_pair(COLOR_DIM))


def draw_score(win, score_l, score_r, w, diff_name):
    attr_s = curses.color_pair(COLOR_SCORE) | curses.A_BOLD
    # LEFT SCORE
    left_str = f" ◄ YOU: {score_l} "
    right_str = f" AI: {score_r} ► "
    safe_addstr(win, 0, 2, left_str, attr_s)
    safe_addstr(win, 0, w - len(right_str) - 1, right_str,
                curses.color_pair(COLOR_AI) | curses.A_BOLD)
    # DIFFICULT IN THE MIDDLE
    diff_str = f"[ {diff_name} ]"
    safe_addstr(win, 0, (w - len(diff_str)) // 2, diff_str,
                curses.color_pair(COLOR_HUD))


def draw_paddle(win, paddle, col):
    for i in range(paddle.length):
        y = int(paddle.y) + i
        ch = "█" if i in (0, paddle.length - 1) else "▓"
        safe_addstr(win, y, paddle.x, ch, curses.color_pair(col) | curses.A_BOLD)


def draw_ball(win, ball):
    safe_addstr(win, int(ball.y), int(ball.x), "●",
                curses.color_pair(COLOR_BALL) | curses.A_BOLD)


def overlay_pause(win, h, w):
    msg = "  ⏸  PAUSED  —  P: CONTINUE  Q: MENU  "
    x = (w - len(msg)) // 2
    safe_addstr(win, h // 2, x, msg,
                curses.color_pair(COLOR_PAUSE) | curses.A_REVERSE | curses.A_BOLD)


def overlay_win(win, h, w, winner):
    if winner == "player":
        msg1 = "  🏆  CONGRATULATIONS! YOU WIN!  🏆  "
        msg2 = "  [ Enter: PLAY AGAIN  |  Q: MENU ]  "
    else:
        msg1 = "  🤖  AI WIN!  🤖  "
        msg2 = "  [ Enter: PLAY AGAIN  |  Q: MENU ]  "
    center_text(win, h // 2 - 1, msg1,
                curses.color_pair(COLOR_WIN) | curses.A_BOLD | curses.A_REVERSE)
    center_text(win, h // 2 + 1, msg2,
                curses.color_pair(COLOR_MENU) | curses.A_REVERSE)


def play_game(stdscr, diff_name):
    """THE MAIN LOOP OF THE GAME True → PLAY AGAIN, False → RETURN THE MAIN MENU."""
    cfg = DIFFICULTIES[diff_name]
    h, w = stdscr.getmaxyx()

    # MINIMUM SCREEN SIZE CHECK
    if h < 20 or w < 50:
        stdscr.erase()
        center_text(stdscr, h // 2 - 1,
                    "Terminal is too small! At least it must be 50x20.",
                    curses.color_pair(COLOR_BALL) | curses.A_BOLD)
        center_text(stdscr, h // 2 + 1, "Press any key...",
                    curses.color_pair(COLOR_DIM))
        stdscr.refresh()
        stdscr.getch()
        return False

    score_limit = cfg["score_limit"]
    cy = h // 2
    cx = w // 2

    # RACKETS
    left_paddle  = Paddle(1,       cy, PADDLE_LEN)
    right_paddle = Paddle(w - 2,   cy, PADDLE_LEN)

    # BALL
    ball = Ball(cx, cy, cfg["ball_speed"])

    score_l, score_r = 0, 0
    paused = False
    winner = None

    # AI TARGET NOISE
    ai_target_offset = 0.0
    ai_target_update = 0

    # GETCH NON BLOCKING PROCESSING
    stdscr.nodelay(True)
    stdscr.timeout(16)  # ~60fps

    last_time = time.time()

    while True:
        key = stdscr.getch()

        # ── ENTERING ────────────────────────────────────────────────
        if key in (ord('q'), ord('Q'), 27):
            stdscr.nodelay(False)
            return False

        if key in (ord('p'), ord('P')):
            paused = not paused

        if winner:
            if key in (curses.KEY_ENTER, 10, 13):
                stdscr.nodelay(False)
                return True   # tekrar oyna
            if key in (ord('q'), ord('Q'), 27):
                stdscr.nodelay(False)
                return False
        else:
            if not paused:
                if key in (ord('w'), ord('W'), curses.KEY_UP):
                    left_paddle.move_up(top_bound=1)
                if key in (ord('s'), ord('S'), curses.KEY_DOWN):
                    left_paddle.move_down(bottom_bound=h - 1)

        # ── PHYSICS ──────────────
        if not paused and winner is None:
            ball.move()

            # TOP/BOTTOM REFLECTION
            if ball.y <= 1:
                ball.y = 1.0
                ball.vy = abs(ball.vy)
            if ball.y >= h - 2:
                ball.y = float(h - 2)
                ball.vy = -abs(ball.vy)

            bx, by = int(ball.x), int(ball.y)

            # LEFT RACKET PROCESSING
            if (bx <= left_paddle.x + 1 and
                    left_paddle.top <= by <= left_paddle.bottom and
                    ball.vx < 0):
                ball.x = float(left_paddle.x + 1)
                ball.vx = abs(ball.vx)
                # CHANGE THE DIRECTION
                rel = (by - left_paddle.center()) / (PADDLE_LEN / 2)
                ball.vy += rel * 0.8
                ball.speed_up()

            # RIGHT RACKET COLLISION
            if (bx >= right_paddle.x - 1 and
                    right_paddle.top <= by <= right_paddle.bottom and
                    ball.vx > 0):
                ball.x = float(right_paddle.x - 1)
                ball.vx = -abs(ball.vx)
                rel = (by - right_paddle.center()) / (PADDLE_LEN / 2)
                ball.vy += rel * 0.8
                ball.speed_up()

            # SCORE: LEFT SIDE PASSED → RIGHT SCORE
            if ball.x < 0:
                score_r += 1
                if score_r >= score_limit:
                    winner = "ai"
                else:
                    ball.reset(cx, cy)
                    left_paddle.y  = float(cy - PADDLE_LEN // 2)
                    right_paddle.y = float(cy - PADDLE_LEN // 2)

            # SCORE: RIGHT SIDE PASSED → LEFT SCORE
            elif ball.x >= w - 1:
                score_l += 1
                if score_l >= score_limit:
                    winner = "player"
                else:
                    ball.reset(cx, cy)
                    left_paddle.y  = float(cy - PADDLE_LEN // 2)
                    right_paddle.y = float(cy - PADDLE_LEN // 2)

            # ── AI LOGIC ────────────────────────────────────────
            ai_target_update -= 1
            if ai_target_update <= 0:
                ai_target_update = max(1, int(8 - cfg["ai_speed"] * 6))
                ai_target_offset = random.uniform(
                    -cfg["ai_error"], cfg["ai_error"])

            # AI PRECISION
            if ball.vx > 0:   # THE BALL COMING TO THE AI
                ai_target = ball.y + ai_target_offset
            else:             # THE BALL COMING TO THE PLAYER → MOVE THE CENTER
                ai_target = cy + ai_target_offset * 0.3

            right_paddle.move_toward(
                ai_target,
                cfg["ai_speed"],
                top_bound=1,
                bottom_bound=h - 1
            )

        # ── DRAW ────────────────────────────────────────────────
        stdscr.erase()
        draw_court(stdscr, h, w)
        draw_score(stdscr, score_l, score_r, w, diff_name)
        draw_paddle(stdscr, left_paddle,  COLOR_PADDLE)
        draw_paddle(stdscr, right_paddle, COLOR_AI)
        draw_ball(stdscr, ball)

        # CONTROLS INFO BOTTOM
        hint = " W/S: MOVEMENT  |  P: PAUSE  |  Q: MENU "
        safe_addstr(stdscr, h - 1, (w - len(hint)) // 2, hint,
                    curses.color_pair(COLOR_DIM))

        if paused and winner is None:
            overlay_pause(stdscr, h, w)

        if winner:
            overlay_win(stdscr, h, w, winner)

        stdscr.refresh()
        time.sleep(0.005)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN POINT
# ══════════════════════════════════════════════════════════════════════════════
def main(stdscr):
    curses.curs_set(0)
    init_colors()
    stdscr.keypad(True)

    while True:
        action, param = main_menu(stdscr)

        if action == "quit":
            break

        elif action == "help":
            help_screen(stdscr)

        elif action == "play":
            current_diff = param
            replay = True
            while replay:
                replay = play_game(stdscr, current_diff)


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
