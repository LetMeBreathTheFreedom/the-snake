"""Проверки правил игры, управления и отрисовки."""

from unittest.mock import Mock

import pygame
import pytest

from conftest import StopInfiniteLoop


@pytest.mark.parametrize(
    'position, direction, expected',
    [
        ((0, 0), (-1, 0), (620, 0)),
        ((620, 0), (1, 0), (0, 0)),
        ((0, 0), (0, -1), (0, 460)),
        ((0, 460), (0, 1), (0, 0)),
    ],
)
def test_wraparound(snake, position, direction, expected):
    snake.positions = [position]
    snake.direction = direction
    snake.move()
    assert snake.positions == [expected]
    assert snake.last == position


def test_growth_keeps_tail(snake):
    original = snake.get_head_position()
    snake.move()
    snake.grow()
    assert snake.length == len(snake.positions) == 2
    assert snake.positions[-1] == original
    assert snake.last is None
    snake.move()
    assert len(snake.positions) == 2
    assert snake.last == original


def test_reset_clears_previous_round(snake, _the_snake):
    snake.move()
    snake.grow()
    snake.next_direction = _the_snake.UP
    snake.reset()
    assert snake.positions == [_the_snake.START_POSITION]
    assert snake.length == 1
    assert snake.direction in _the_snake.DIRECTIONS
    assert snake.next_direction is None
    assert snake.last is None


def test_apple_uses_only_free_cell(_the_snake):
    free_cell = (40, 60)
    occupied = _the_snake.ALL_CELLS - {free_cell}
    apple = _the_snake.Apple(occupied)
    assert apple.position == free_cell
    apple.randomize_position(_the_snake.ALL_CELLS)
    assert apple.position is None
    apple.draw()


@pytest.mark.parametrize(
    'direction, keys, expected',
    [
        ((1, 0), [pygame.K_LEFT], (1, 0)),
        ((0, -1), [pygame.K_DOWN], (0, -1)),
        ((-1, 0), [pygame.K_RIGHT], (-1, 0)),
        ((0, 1), [pygame.K_UP], (0, 1)),
        ((1, 0), [pygame.K_UP], (0, -1)),
        ((1, 0), [pygame.K_UP, pygame.K_LEFT], (0, -1)),
        ((1, 0), [pygame.K_UP, pygame.K_a], (0, -1)),
    ],
)
def test_keyboard_turns(snake, _the_snake, monkeypatch,
                        direction, keys, expected):
    snake.direction = direction
    events = [pygame.event.Event(pygame.KEYDOWN, key=key) for key in keys]
    monkeypatch.setattr(pygame.event, 'get', lambda: events)
    _the_snake.handle_keys(snake)
    snake.update_direction()
    assert snake.direction == expected
    assert snake.next_direction is None


@pytest.mark.parametrize(
    'event',
    [pygame.event.Event(pygame.QUIT),
     pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
)
def test_exit(snake, _the_snake, monkeypatch, event):
    quit_mock = Mock()
    monkeypatch.setattr(pygame.event, 'get', lambda: [event])
    monkeypatch.setattr(pygame, 'quit', quit_mock)
    with pytest.raises(SystemExit):
        _the_snake.handle_keys(snake)
    quit_mock.assert_called_once_with()


def run_one_frame(module, monkeypatch, snake, apple):
    """Выполнить один настоящий кадр основного цикла."""
    monkeypatch.setattr(module, 'Snake', lambda: snake)
    monkeypatch.setattr(module, 'Apple', lambda occupied: apple)
    monkeypatch.setattr(pygame.event, 'get', lambda: [])
    frame_clock = Mock()
    frame_clock.tick.side_effect = [None, StopInfiniteLoop]
    monkeypatch.setattr(module, 'clock', frame_clock)
    with pytest.raises(StopInfiniteLoop):
        module.main()


def test_main_eats_and_draws(snake, apple, _the_snake, monkeypatch):
    apple.position = (340, 240)
    run_one_frame(_the_snake, monkeypatch, snake, apple)
    assert snake.length == len(snake.positions) == 2
    assert apple.position not in snake.positions
    assert _the_snake.screen.get_at((345, 245))[:3] == _the_snake.SNAKE_COLOR


def test_main_resets_after_self_collision(snake, apple,
                                         _the_snake, monkeypatch):
    snake.positions = [(40, 40), (40, 60), (60, 60), (60, 40), (80, 40)]
    snake.length = len(snake.positions)
    apple.position = (200, 200)
    run_one_frame(_the_snake, monkeypatch, snake, apple)
    assert snake.positions == [_the_snake.START_POSITION]
    assert snake.length == 1
    assert apple.position not in snake.positions
    assert _the_snake.screen.get_at((45, 45))[:3] == (0, 0, 0)


def test_main_can_enter_vacated_tail(snake, apple, _the_snake, monkeypatch):
    snake.positions = [(40, 40), (40, 60), (60, 60), (60, 40)]
    snake.length = len(snake.positions)
    apple.position = (200, 200)
    run_one_frame(_the_snake, monkeypatch, snake, apple)
    assert snake.get_head_position() == (60, 40)
    assert snake.length == 4
    assert _the_snake.screen.get_at((65, 45))[:3] == _the_snake.SNAKE_COLOR


def test_main_restarts_when_board_is_filled(snake, apple,
                                           _the_snake, monkeypatch):
    apple.position = (340, 240)
    snake.positions = [
        _the_snake.START_POSITION,
        *(_the_snake.ALL_CELLS - {apple.position, _the_snake.START_POSITION}),
    ]
    snake.length = len(snake.positions)
    run_one_frame(_the_snake, monkeypatch, snake, apple)
    assert snake.length == 1
    assert apple.position in _the_snake.ALL_CELLS - set(snake.positions)
