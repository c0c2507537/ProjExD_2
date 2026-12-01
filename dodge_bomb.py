import os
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
    bk_img = pg.display.set_mode((WIDTH, HEIGHT))
    pg.draw.rect(bk_img, (0, 0, 0), [0, 0, WIDTH, HEIGHT])

    bk_img.set_colorkey((0, 0, 0))

    fonto = pg.font.Font(None,100)  # フォントサイズ100の白い文字を指定
    txt = fonto.render("Game Over", True, (255, 255, 255))
    bk_img.blit(bk_img, [0, 0])
    bk_img.blit(txt, [WIDTH/2-200, HEIGHT/2-50])
    screen.blit(bk_img, [0, 0])
    kouka1 = pg.image.load("fig/8.png")
    kouka2 = pg.image.load("fig/8.png")
    screen.blit(kouka1, [WIDTH/2-325, HEIGHT/2-50])
    screen.blit(kouka2, [WIDTH/2+225, HEIGHT/2-50])
    pg.display.update()
    time.sleep(5)

def change_img(kk_img: pg.Surface) -> dict[tuple[int, int], pg.Surface]:
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 1.0),  # キー押下がないとき
        (+5, 0): pg.transform.rotozoom(kk_img, 0, 1.0),  # 右
        (+5, -5): pg.transform.rotozoom(kk_img, 30, 1.0),  # 右上
        (0, -5): pg.transform.rotozoom(kk_img, 60, 1.0),  # 上
        (-5, -5): pg.transform.rotozoom(kk_img, 30, 1.0),  # 左上
        (-5, 0): pg.transform.rotozoom(kk_img, 60, 1.0),  # 左
        (-5, +5): pg.transform.rotozoom(kk_img, 0, 1.0),  # 左下
        (0, +5): pg.transform.rotozoom(kk_img, 90, 1.0),  # 下
        (+5, +5): pg.transform.rotozoom(kk_img, 60, 1.0),  # 右下
    }
    return kk_dict

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.png")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))  # 空のサーフェースを作る
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 赤い円を描写
    bb_img.set_colorkey((0, 0, 0)) 
    bb_rct = bb_img.get_rect()
    bb_rct.centerx = random.randint(0,WIDTH)
    bb_rct.centery = random.randint(0,HEIGHT)
    vx,vy = +5,+5  # 爆弾の速度設定
    clock = pg.time.Clock()
    tmr = 0

    change_img(kk_img)
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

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
        for key, delta in DELTA.items():#練習１
            if key_lst[key]:
                sum_mv[0] += delta[0]
                sum_mv[1] += delta[1]
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True,True):  # 画面外にでるなら
             kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 後進前の位置に戻す

        screen.blit(kk_img, kk_rct)
        bb_rct.move_ip(vx,vy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1 
        if not tate:
            vy *= -1
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(70)

if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
