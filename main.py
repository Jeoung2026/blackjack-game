import pygame
import random
import os
import asyncio

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()


owned_superpower_keys = []
win_streak = 0  
total_wins = 0 
tutorial_done = False 

def load_assets():
    assets = {"cards": {}, "player": {}, "powers": {}, "back": None, "sounds": {}}
    shapes = ["heart", "spade", "diamond", "clover"]
    values = [str(i) for i in range(1, 11)] + ["j", "q", "k"]
    
    # 카드 뒷면 생성
    back = pygame.Surface((80, 110)); back.fill((30, 40, 60))
    assets["back"] = back

    # 카드 이미지 로드
    for s in shapes:
        assets["cards"][s] = {}
        for v in values:
            path = f"cards/{s}/{v}.png"
            try:
                img = pygame.image.load(path).convert_alpha()
                assets["cards"][s][v] = pygame.transform.scale(img, (80, 110))
            except:
                surf = pygame.Surface((80, 110)); surf.fill((150, 150, 150))
                assets["cards"][s][v] = surf
                
    # 플레이어 이미지 로드
    for name in ["choice", "dead", "win"]:
        path = f"playerimage/{name}.jpg"
        try:
            assets["player"][name] = pygame.transform.scale(pygame.image.load(path), (230, 230))
        except:
            assets["player"][name] = pygame.Surface((230, 230))
            
    # 아이템 이미지 로드
    power_files = {"gravity": "gravity.jpg", "mutation": "mutation.jpg", "immortality": "immortality.jpg", "reality_warp": "reality_warp.jpg", "logic_glitch": "logic_glitch.jpg"}
    for key, filename in power_files.items():
        path = f"item/{filename}"
        try:
            img = pygame.image.load(path).convert_alpha()
            assets["powers"][key] = pygame.transform.scale(img, (50, 50))
        except:
            surf = pygame.Surface((50, 50)); surf.fill((200, 100, 255)); assets["powers"][key] = surf

    sound_paths = {"flip": "sound/flip.ogg", "bgm": "sound/bgmusic.ogg", "win": "sound/win.ogg", "lose": "sound/lose.ogg"}
    for key, path in sound_paths.items():
        try: 
            assets["sounds"][key] = pygame.mixer.Sound(path)
        except: 
            assets["sounds"][key] = None
            
    return assets

def calculate_score(hand, opened, logic_glitch_active=False):
    score, aces = 0, 0
    for i, is_open in enumerate(opened):
        if is_open:
            val = 10 if hand[i][1] in ["j", "q", "k"] else int(hand[i][1])
            if val == 1: aces += 1; score += 11
            else: score += val
    while score > 21 and aces > 0: score -= 10; aces -= 1
    if logic_glitch_active and score > 0: return score + 0.5
    return score

async def main():
    global owned_superpower_keys, win_streak, total_wins, tutorial_done
    
    SCREEN_WIDTH, SCREEN_HEIGHT = 1000, 700
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Blackjack Tower")
    
    fonts = {
        "title": pygame.font.SysFont("arial", 100, bold=True),
        "sum": pygame.font.SysFont("arial", 28, bold=True),
        "res": pygame.font.SysFont("arial", 70, bold=True),
        "ui": pygame.font.SysFont("arial", 20, bold=True),
        "item": pygame.font.SysFont("arial", 22, bold=True),
        "streak": pygame.font.SysFont("arial", 30, bold=True),
        "retry": pygame.font.SysFont("arial", 45, bold=True)
    }
    
    assets = load_assets()
    clock = pygame.time.Clock()

    # 시작 화면
    waiting_for_start = True
    while waiting_for_start:
        screen.fill((15, 10, 30))
        title_main = fonts["title"].render("! BlackJack !", True, (220, 150, 255))
        screen.blit(title_main, (SCREEN_WIDTH//2 - title_main.get_width()//2, 200))
        
        if (pygame.time.get_ticks() // 500) % 2 == 0:
            start_msg = fonts["item"].render("CLICK OR PRESS ANY KEY TO START", True, (180, 180, 180))
            screen.blit(start_msg, (SCREEN_WIDTH//2 - start_msg.get_width()//2, 500))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return
            if event.type in [pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN]:
                if assets["sounds"]["flip"]:
                    assets["sounds"]["flip"].set_volume(0.1)
                    assets["sounds"]["flip"].play()
                waiting_for_start = False
        await asyncio.sleep(0)

    if assets["sounds"]["bgm"]:
        assets["sounds"]["bgm"].play(-1)
        assets["sounds"]["bgm"].set_volume(0.4)

    # 튜토리얼 루프
    if not tutorial_done:
        tutorial_steps = [
            {"txt": "Goal: Reach 21 or beat the opponent.", "img_key": "back"},
            {"txt": "Use ARROWS to select card, ENTER to open it.", "img_key": "choice"},
            {"txt": "Press 'L' to open SUPERPOWER menu.", "img_key": "powers"},
            {"txt": "Win 2 games in a row for a new Power.", "img_key": "win"}
        ]
        step = 0
        while step < len(tutorial_steps):
            screen.fill((20, 20, 30))
            pygame.draw.rect(screen, (40, 45, 60), (150, 180, 700, 340), border_radius=15)
            pygame.draw.rect(screen, (0, 255, 255), (150, 180, 700, 340), 2, border_radius=15)
            
            curr = tutorial_steps[step]
            img_to_draw = assets["back"] if curr["img_key"] == "back" else (assets["player"].get(curr["img_key"]) or assets["powers"].get("gravity"))
            if img_to_draw:
                scale_size = (120, 160) if curr["img_key"] == "back" else (150, 150)
                scaled_img = pygame.transform.scale(img_to_draw, scale_size)
                screen.blit(scaled_img, (500 - scaled_img.get_width()//2, 210))
            
            txt = fonts["item"].render(curr["txt"], True, (255, 255, 255))
            screen.blit(txt, (500 - txt.get_width()//2, 390))
            guide_txt = fonts["ui"].render("[ Press ENTER to Continue ]", True, (0, 255, 255))
            screen.blit(guide_txt, (500 - guide_txt.get_width()//2, 470))
            
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT: return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    if assets["sounds"]["flip"]: assets["sounds"]["flip"].play()
                    step += 1
            await asyncio.sleep(0)
        tutorial_done = True

    # 메인 게임
    while True:
        power_pool = ["gravity", "mutation", "immortality", "reality_warp", "logic_glitch"]
        if not owned_superpower_keys: owned_superpower_keys.append(power_pool[0])
        
        power_data = {
            "gravity": {"name": "Gravity Control", "desc": "Add +1 to your current score.", "used": False},
            "mutation": {"name": "Transmutation", "desc": "Change selected card to an Ace.", "used": False},
            "immortality": {"name": "Immortality", "desc": "Prevents death once if you bust.", "used": False},
            "reality_warp": {"name": "Reality Warp", "desc": "Discard and draw a whole new hand.", "used": False},
            "logic_glitch": {"name": "Logic Glitch", "desc": "Passive: Grants +0.5 to your score.", "used": False}
        }
        
        deck = [[s, v] for s in ["heart", "spade", "diamond", "clover"] for v in [str(i) for i in range(1, 11)] + ["j", "q", "k"]]; random.shuffle(deck)
        my_hand, opp_hand = [deck.pop() for _ in range(5)], [deck.pop() for _ in range(5)]
        my_open, opp_open = [False]*5, [False]*5
        selection_idx, shake_amount, turn, recent_card_img = 0, 0, "PLAYER", None
        my_stopped, ai_stopped, game_over, processed_end = False, False, False, False
        result_msg, win_status, result_color, score_modifier, new_power_msg = "", "", (255, 255, 255), 0, ""
        show_inventory = False

        round_running = True
        while round_running:
            my_score = calculate_score(my_hand, my_open, "logic_glitch" in owned_superpower_keys) + score_modifier
            opp_score = calculate_score(opp_hand, opp_open)

            if not game_over:
                if my_score > 21:
                    if "immortality" in owned_superpower_keys and not power_data["immortality"]["used"]:
                        my_open[selection_idx] = False; power_data["immortality"]["used"] = True; my_stopped = True; turn = "AI"; shake_amount = 40
                    else: game_over = True
                elif opp_score > 21 or (my_stopped and ai_stopped): game_over = True

            if game_over and not processed_end:
                if my_score > 21: result_msg, win_status, result_color = "YOU BUSTED", "LOSE", (255, 50, 50)
                elif opp_score > 21: result_msg, win_status, result_color = "OPPONENT BUSTED", "WIN", (50, 255, 50)
                elif my_score > opp_score: result_msg, win_status, result_color = "YOU WIN!", "WIN", (50, 255, 50)
                elif my_score < opp_score: result_msg, win_status, result_color = "YOU LOSE", "LOSE", (255, 50, 50)
                else: result_msg, win_status, result_color = "DRAW", "DRAW", (200, 200, 200)
                
                if win_status == "WIN":
                    if assets["sounds"]["win"]: assets["sounds"]["win"].play()
                    win_streak += 1; total_wins += 1; shake_amount = 30
                    if win_streak % 2 == 0 and len(owned_superpower_keys) < len(power_pool):
                        new_key = power_pool[len(owned_superpower_keys)]; owned_superpower_keys.append(new_key); new_power_msg = f"NEW POWER: {power_data[new_key]['name']}!"
                elif win_status == "LOSE":
                    if assets["sounds"]["lose"]: assets["sounds"]["lose"].play()
                    win_streak = 0
                processed_end = True

            for event in pygame.event.get():
                if event.type == pygame.QUIT: return
                if event.type == pygame.KEYDOWN:
                    if game_over and event.key == pygame.K_r: round_running = False
                    if event.key == pygame.K_l: 
                        show_inventory = not show_inventory
                        if assets["sounds"]["flip"]: assets["sounds"]["flip"].play()
                    if not game_over and not show_inventory and turn == "PLAYER":
                        if event.key == pygame.K_LEFT: selection_idx = (selection_idx - 1) % 5
                        elif event.key == pygame.K_RIGHT: selection_idx = (selection_idx + 1) % 5
                        elif event.key == pygame.K_RETURN and not my_open[selection_idx]:
                            my_open[selection_idx] = True
                            if assets["sounds"]["flip"]: assets["sounds"]["flip"].play()
                            recent_card_img = assets["cards"][my_hand[selection_idx][0]][my_hand[selection_idx][1]]
                            shake_amount = 12; turn = "AI"
                        elif event.key == pygame.K_SPACE: 
                            my_stopped = True; turn = "AI"
                    elif show_inventory and not game_over:
                        keys = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]
                        for i, pk in enumerate(owned_superpower_keys):
                            if event.key == keys[i] and not power_data[pk]["used"]:
                                if pk == "gravity": score_modifier += 1
                                elif pk == "mutation": my_hand[selection_idx] = (my_hand[selection_idx][0], "1")
                                elif pk == "reality_warp": my_hand = [deck.pop() for _ in range(5)]; my_open = [False]*5
                                power_data[pk]["used"] = True; shake_amount = 25; show_inventory = False
                                if assets["sounds"]["win"]: assets["sounds"]["win"].play()

            if not game_over and turn == "AI" and not ai_stopped:
                unopened = [i for i, o in enumerate(opp_open) if not o]
                if unopened and (opp_score < 17 or (opp_score < my_score <= 21)):
                    target = random.choice(unopened); opp_open[target] = True
                    recent_card_img = assets["cards"][opp_hand[target][0]][opp_hand[target][1]]
                    if assets["sounds"]["flip"]: assets["sounds"]["flip"].play()
                    shake_amount = 8
                else: ai_stopped = True
                if not my_stopped: turn = "PLAYER"

            screen.fill((20, 20, 30))
            off_x = random.randint(-shake_amount, shake_amount) if shake_amount > 0 else 0
            off_y = random.randint(-shake_amount, shake_amount) if shake_amount > 0 else 0
            if shake_amount > 0: shake_amount -= 1

            pygame.draw.rect(screen, (40, 40, 50), (720 + off_x, 20 + off_y, 250, 320))
            if recent_card_img: screen.blit(pygame.transform.scale(recent_card_img, (180, 250)), (755 + off_x, 50 + off_y))

            streak_surf = fonts["streak"].render(f"STREAK: {win_streak} | TOTAL: {total_wins}", True, (255, 255, 100))
            screen.blit(streak_surf, (30 + off_x, 20 + off_y))
            
            for i in range(5):
                screen.blit(assets["cards"][opp_hand[i][0]][opp_hand[i][1]] if opp_open[i] else assets["back"], (50+i*95+off_x, 100+off_y))
                p_pos = (350+i*95+off_x, 500+off_y)
                screen.blit(assets["cards"][my_hand[i][0]][my_hand[i][1]] if my_open[i] else assets["back"], p_pos)
                if i == selection_idx and not game_over: pygame.draw.rect(screen, (0, 255, 255), (p_pos[0]-5, p_pos[1]-5, 90, 120), 3)

            p_img = assets["player"]["win" if (game_over and win_status=="WIN") else "dead" if (game_over and win_status=="LOSE") else "choice"]
            screen.blit(p_img, (20+off_x, 420+off_y))

            pygame.draw.rect(screen, (50, 50, 70), (375+off_x, 330+off_y, 250, 70), border_radius=15)
            score_t = fonts["sum"].render(f"YOU: {my_score}  OPP: {opp_score}", True, (255, 255, 255))
            screen.blit(score_t, (500-score_t.get_width()//2 + off_x, 365-score_t.get_height()//2 + off_y))

            pygame.draw.rect(screen, (40, 45, 70), (0, 650, 1000, 50))
            pygame.draw.line(screen, (0, 255, 255), (0, 650), (1000, 650), 3)
            guide_text = "[R] RESTART MATCH" if game_over else "[L] POWERS  [ENT] OPEN  [SPC] STOP"
            guide_surf = fonts["ui"].render(guide_text, True, (255, 255, 255))
            screen.blit(guide_surf, (500 - guide_surf.get_width()//2, 663))

            if game_over:
                res_ov = pygame.Surface((1000, 700), pygame.SRCALPHA); res_ov.fill((0, 0, 0, 180)); screen.blit(res_ov, (0, 0))
                msg = fonts["res"].render(result_msg, True, result_color)
                screen.blit(msg, (500 - msg.get_width()//2, 280))
                if new_power_msg:
                    sub = fonts["item"].render(new_power_msg, True, (255, 255, 0))
                    screen.blit(sub, (500 - sub.get_width()//2, 370))
                retry_surf = fonts["retry"].render("PRESS [R] TO RESTART", True, (255, 255, 255))
                screen.blit(retry_surf, (500 - retry_surf.get_width()//2, 480))

            if show_inventory and not game_over:
                inv_ov = pygame.Surface((1000, 700), pygame.SRCALPHA); inv_ov.fill((0, 0, 0, 210)); screen.blit(inv_ov, (0, 0))
                pygame.draw.rect(screen, (40, 45, 60), (150, 120, 700, 460), border_radius=20)
                pygame.draw.rect(screen, (0, 255, 255), (150, 120, 700, 460), 2, border_radius=20)
                title_inv = fonts["streak"].render("SUPERPOWERS", True, (0, 255, 255))
                screen.blit(title_inv, (500 - title_inv.get_width()//2, 140))
                for i, pk in enumerate(owned_superpower_keys):
                    screen.blit(assets["powers"][pk], (200, 200+i*70))
                    c = (120, 120, 120) if power_data[pk]["used"] else (255, 255, 255)
                    name_t = fonts["item"].render(f"[{i+1}] {power_data[pk]['name']}", True, c)
                    desc_t = fonts["ui"].render(power_data[pk]['desc'], True, (180, 180, 180))
                    screen.blit(name_t, (270, 200+i*70))
                    screen.blit(desc_t, (270, 230+i*70))
                close_txt = fonts["ui"].render("[L] CLOSE MENU", True, (255, 100, 100))
                screen.blit(close_txt, (500 - close_txt.get_width()//2, 540))

            pygame.display.flip()
            await asyncio.sleep(0)
            clock.tick(30)

if __name__ == "__main__":
    asyncio.run(main())
