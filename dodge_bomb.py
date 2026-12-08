import os
import math
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {  # 練習１
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0)
        }
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(rct:pg.rect) -> tuple[bool,bool]:
    """
    Rectが画面内にあるかを横方向・縦方向で判定する関数
    引数：こうかとんRect or 爆弾Rect 
    戻り値：タプル（横方向判定結果、縦方向判定結果）
    画面内ならTrue, 画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:
        tate = False
    return yoko, tate

def gameover(screen: pg.surface) -> None:
    """
    ゲームオーバー画面を表示する関数
    引数：画面Surface
    戻り値：なし
    """
    # 黒い背景用のSurfaceを作り、完全に不透明にする
    bk_img = pg.Surface((WIDTH, HEIGHT))
    bk_img.fill((0, 0, 0))
    bk_img.set_alpha(255)
    # 白い「Game Over」の左右に泣いているこうかとんを配置する
    fonto = pg.font.Font(None, 100)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    bk_img.blit(txt, txt_rct)
    kk_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 1.2)
    left_kk_rct = kk_img.get_rect(midright=(txt_rct.left - 20, txt_rct.centery))
    right_kk_rct = kk_img.get_rect(midleft=(txt_rct.right + 20, txt_rct.centery))
    bk_img.blit(kk_img, left_kk_rct)
    bk_img.blit(kk_img, right_kk_rct)
    # 完成した画面を表示して5秒待つ
    screen.blit(bk_img, (0, 0))
    pg.display.update()
    time.sleep(5)

def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動量に応じたこうかとん画像の辞書を作成する関数
    引数：なし
    戻り値：移動量タプルをキー、回転後のSurfaceを値とする辞書
    """
    # 元画像は左向きなので、各移動方向に合わせて回転する
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 1.0),  # 停止中
        (+5, 0): pg.transform.rotozoom(kk_img, 180, 1.0),  # 右
        (+5, -5): pg.transform.rotozoom(kk_img, 225, 1.0),  # 右上
        (0, -5): pg.transform.rotozoom(kk_img, 270, 1.0),  # 上
        (-5, -5): pg.transform.rotozoom(kk_img, 315, 1.0),  # 左上
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 1.0),  # 左
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 1.0),  # 左下
        (0, +5): pg.transform.rotozoom(kk_img, 90, 1.0),  # 下
        (+5, +5): pg.transform.rotozoom(kk_img, 135, 1.0),  # 右下
    }
    return kk_dict

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    大きさの異なる爆弾画像と加速度のリストを作成する関数
    引数：なし
    戻り値：爆弾画像のリストと加速度のリストのタプル
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs

def get_bomb_vct(
    org: tuple[int, int],
    dst: tuple[int, int],
    current_xy: tuple[float, float]
) -> tuple[float, float]:
    """
    爆弾からこうかとんへ向かう移動ベクトルを計算する関数
    引数：爆弾の座標、こうかとんの座標、現在の移動方向
    戻り値：追尾方向または現在の移動方向を表すベクトル
    """
    dx = dst[0] - org[0]
    dy = dst[1] - org[1]
    distance = math.hypot(dx, dy)
    if distance < 300:
        return current_xy
    scale = math.sqrt(50) / distance
    return dx * scale, dy * scale

def main():
    """
    逃げろ！こうかとんのゲームを実行する関数
    引数：なし
    戻り値：なし
    """
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.png")    
    # ゲームループの前に方向別画像辞書を作成する
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    # 爆弾の大きさと加速度の段階をあらかじめ用意する
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.centerx = random.randint(bb_rct.width // 2, WIDTH - bb_rct.width // 2)
    bb_rct.centery = random.randint(bb_rct.height // 2, HEIGHT - bb_rct.height // 2)
    vx,vy = +5,+5  # 爆弾の速度設定
    clock = pg.time.Clock()
    tmr = 0

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        # 500フレームごとに爆弾を大きくし、移動速度も上げる
        level = min(tmr // 500, len(bb_imgs) - 1)
        bb_img = bb_imgs[level]
        bb_rct = bb_img.get_rect(center=bb_rct.center)
        bb_rct.clamp_ip(screen.get_rect())

        if kk_rct.colliderect(bb_rct):  # 爆弾と衝突したら
            print("ゲームオーバー")
            gameover(screen)
            return
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]

        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        # 押されたキーの移動量を合計する
        for key, delta in DELTA.items():#練習１
            if key_lst[key]:
                sum_mv[0] += delta[0]
                sum_mv[1] += delta[1]
        # 合計移動量をタプルにして、対応する向きの画像を選ぶ
        kk_img = kk_imgs[tuple(sum_mv)]
        kk_rct = kk_img.get_rect(center=kk_rct.center)
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True,True):  # 画面外にでるなら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
            kk_rct.clamp_ip(screen.get_rect())

        screen.blit(kk_img, kk_rct)
        bb_acc = bb_accs[level]
        # こうかとんとの距離に応じて爆弾の移動方向を更新する
        vx, vy = get_bomb_vct(bb_rct.center, kk_rct.center, (vx, vy))
        bb_rct.move_ip(vx * bb_acc, vy * bb_acc)
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1
        bb_rct.clamp_ip(screen.get_rect())
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(70)

if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
