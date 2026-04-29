import re

import pytest

pytestmark = pytest.mark.e2e


def test_user_can_start_game_place_stone_and_receive_ai_move(page, live_server_url):
    page.goto(live_server_url)

    page.locator("#difficulty").select_option("medium")
    page.locator(".cell").nth(7 * 15 + 7).click()

    page.locator(".cell.black").first.wait_for()
    page.locator(".cell.white").first.wait_for()
    assert re.search(r"轮到你了|你赢了|电脑赢了|平局", page.locator("#status").inner_text())


def test_clicking_occupied_cell_does_not_change_board(page, live_server_url):
    page.goto(live_server_url)

    center = page.locator(".cell").nth(7 * 15 + 7)
    center.click()
    black_count = page.locator(".cell.black").count()
    center.click(force=True)

    assert page.locator(".cell.black").count() == black_count


def test_restart_clears_board_and_preserves_selected_difficulty(page, live_server_url):
    page.goto(live_server_url)

    page.locator("#difficulty").select_option("hard")
    page.locator(".cell").nth(7 * 15 + 7).click()
    page.locator(".cell.white").first.wait_for()
    page.locator("#restart").click()
    page.wait_for_timeout(800)

    assert page.locator(".cell.black").count() == 0
    assert page.locator("#difficulty").input_value() == "hard"


def test_network_error_shows_error_message(page, live_server_url):
    page.route("**/api/new-game", lambda route: route.abort())
    page.goto(live_server_url)
    page.wait_for_timeout(500)

    assert "无法连接后端" in page.locator("#status").inner_text()


def test_corner_intersections_are_clickable(page, live_server_url):
    page.goto(live_server_url)

    page.locator(".cell").first.click()

    assert page.locator(".cell.black").count() == 1
