import telebot
from telebot import types
import random
import time
import json
import os
from threading import Timer, Lock, RLock
from datetime import datetime, timedelta
import string
import hashlib
import sys
import signal

# ====================== КОНФИГУРАЦИЯ ======================
TOKEN = os.getenv('BOT_TOKEN', '8019174987:AAFd_qG434htnd94mnCOZfd2ejD0hgTGUJk')
ADMIN_PASSWORD_HASH = hashlib.sha256('18472843'.encode()).hexdigest()

OWNER_USERNAME = '@kyniks'
CHANNEL_USERNAME = '@werdoxz_wiinere'
CHAT_LINK = 'https://t.me/+B7u5OmPsako4MTAy'

# Файлы для хранения данных
DATA_FILE = 'bot_data.json'
USERNAME_CACHE_FILE = 'username_cache.json'
PROMO_FILE = 'promocodes.json'
BUSINESS_FILE = 'business_data.json'
CLAN_FILE = 'clan_data.json'
ACHIEVEMENTS_FILE = 'achievements.json'
QUESTS_FILE = 'quests_data.json'
EVENT_FILE = 'event_data.json'
CASES_FILE = 'cases_data.json'
ORDERS_FILE = 'orders.json'
CHEQUES_FILE = 'cheques.json'
MICE_FILE = 'mice_data.json'
PETS_FILE = 'pets_data.json'
TICTACTOE_FILE = 'tictactoe_data.json'
LOTTERY_FILE = 'lottery_data.json'
BANK_FILE = 'bank_data.json'
CHECKS_FILE = 'checks_data.json'
ALMAZY_FILE = 'almazy_data.json'
REFERRALS_FILE = 'referrals_data.json'
ACHIEVEMENTS_LIST_FILE = 'achievements_list.json'
ADMIN_STATS_FILE = 'admin_stats.json'

MAX_BET = 100000000
GAME_TIMEOUT = 300

# ====================== ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ======================
users = {}
username_cache = {}
game_timers = {}
crash_update_timers = {}
admin_users = set()
promocodes = {}
orders = {}
next_order_id = 1
cheques = {}
user_cases = {}
user_achievements = {}
user_quests = {}
clans = {}
businesses = {}
event_data = {'active': True, 'participants': {}, 'leaderboard': [], 'last_update': time.time()}
jackpot = {'total': 0, 'last_winner': None, 'last_win_time': None, 'history': []}
daily_reward = {}
tictactoe_games = {}
lottery = {'pot': 0, 'tickets': {}, 'last_win': None, 'end_time': time.time() + 86400}
bank_data = {'loans': {}, 'deposits': {}}
checks = {}
almazy = {'users': {}, 'total': 0}
tower_games = {}
football_games = {}
basketball_games = {}
exchange_rates = {
    'krds_to_credits': 100,
    'credits_to_krds': 90
}

# Достижения
ACHIEVEMENTS = {
    'first_win': {'name': '🥇 Первая победа', 'desc': 'Выиграй свою первую игру', 'reward': 5000, 'icon': '🏆'},
    'big_winner': {'name': '💎 Крупный выигрыш', 'desc': 'Выиграй 100,000 за одну игру', 'reward': 25000, 'icon': '💰'},
    'high_roller': {'name': '👑 Хайроллер', 'desc': 'Сделай ставку 1,000,000', 'reward': 50000, 'icon': '💎'},
    'game_master': {'name': '🎮 Игровой мастер', 'desc': 'Сыграй 100 игр', 'reward': 100000, 'icon': '🎲'},
    'lucky_streak': {'name': '🍀 Удачная серия', 'desc': 'Выиграй 5 игр подряд', 'reward': 25000, 'icon': '⭐'},
    'millionaire': {'name': '💵 Миллионер', 'desc': 'Накопи 1,000,000 кредиксов', 'reward': 200000, 'icon': '💸'},
    'referral_master': {'name': '👥 Реферальный мастер', 'desc': 'Пригласи 10 друзей', 'reward': 100000, 'icon': '🤝'},
    'business_tycoon': {'name': '🏢 Бизнес-магнат', 'desc': 'Купи 5 бизнесов', 'reward': 150000, 'icon': '💼'},
    'pet_collector': {'name': '🐾 Коллекционер', 'desc': 'Собери всех питомцев', 'reward': 200000, 'icon': '🐕'},
    'tower_climber': {'name': '🗼 Покоритель башни', 'desc': 'Доберись до 10 этажа в Башне', 'reward': 75000, 'icon': '🏗️'},
    'football_star': {'name': '⚽ Футбольная звезда', 'desc': 'Забей 10 голов в футболе', 'reward': 50000, 'icon': '🌟'},
    'basketball_ace': {'name': '🏀 Баскетбольный ас', 'desc': 'Забей 10 голов в баскетболе', 'reward': 50000, 'icon': '🏀'},
}

# ====================== МНОЖИТЕЛИ ДЛЯ МИН ======================
MINES_MULTIPLIERS = {
    1: {0: 1.0, 1: 1.1, 2: 1.2, 3: 1.3, 4: 1.5, 5: 1.7, 6: 2.0, 7: 2.3, 8: 2.7, 9: 3.2, 10: 3.8, 11: 4.5, 12: 5.3, 13: 6.2, 14: 7.2, 15: 8.5, 16: 10.0, 17: 12.0, 18: 14.5, 19: 17.5, 20: 21.0, 21: 25.0, 22: 30.0, 23: 36.0, 24: 43.0, 25: 52.0},
    2: {0: 1.0, 1: 1.2, 2: 1.4, 3: 1.7, 4: 2.0, 5: 2.4, 6: 2.9, 7: 3.5, 8: 4.2, 9: 5.0, 10: 6.0, 11: 7.2, 12: 8.6, 13: 10.3, 14: 12.4, 15: 14.9, 16: 17.9, 17: 21.5, 18: 25.8, 19: 31.0, 20: 37.2, 21: 44.6, 22: 53.5, 23: 64.2, 24: 77.0, 25: 92.4},
    3: {0: 1.0, 1: 1.3, 2: 1.7, 3: 2.2, 4: 2.8, 5: 3.6, 6: 4.7, 7: 6.1, 8: 7.9, 9: 10.3, 10: 13.4, 11: 17.4, 12: 22.6, 13: 29.4, 14: 38.2, 15: 49.7, 16: 64.6, 17: 84.0, 18: 109.2, 19: 142.0, 20: 184.6, 21: 240.0, 22: 312.0, 23: 405.6, 24: 527.3, 25: 685.5},
    4: {0: 1.0, 1: 1.4, 2: 2.0, 3: 2.8, 4: 4.0, 5: 5.7, 6: 8.0, 7: 11.4, 8: 16.2, 9: 23.1, 10: 33.0, 11: 47.1, 12: 67.3, 13: 96.1, 14: 137.3, 15: 196.1, 16: 280.2, 17: 400.3, 18: 571.8, 19: 816.9, 20: 1167.0, 21: 1667.1, 22: 2381.6, 23: 3402.3, 24: 4860.4, 25: 6943.4},
    5: {0: 1.0, 1: 1.5, 2: 2.3, 3: 3.5, 4: 5.3, 5: 8.0, 6: 12.0, 7: 18.1, 8: 27.3, 9: 41.1, 10: 61.9, 11: 93.2, 12: 140.4, 13: 211.5, 14: 318.6, 15: 480.0, 16: 723.3, 17: 1089.9, 18: 1642.2, 19: 2474.7, 20: 3729.1, 21: 5619.6, 22: 8468.7, 23: 12763.3, 24: 19234.9, 25: 28989.5}
}

# ====================== ДАННЫЕ ПИТОМЦЕВ ======================
PETS_DATA = {
    # Кролики
    'rabbit_common': {
        'name': '🐰 Обычный кролик',
        'type': 'rabbit',
        'rarity': 'common',
        'price': 50000,
        'hunger_rate': 1,
        'happiness_rate': 1,
        'income': 100,
        'income_interval': 3600,
        'evolution': 'rabbit_rare',
        'evolution_cost': 100000,
        'description': 'Милый пушистый кролик',
        'signature': 'ru k.y 🐰',
        'icon': '🐰'
    },
    'rabbit_rare': {
        'name': '✨ Редкий кролик',
        'type': 'rabbit',
        'rarity': 'rare',
        'price': 200000,
        'hunger_rate': 0.8,
        'happiness_rate': 1.2,
        'income': 300,
        'income_interval': 3600,
        'evolution': 'rabbit_epic',
        'evolution_cost': 300000,
        'description': 'Кролик с редким окрасом',
        'signature': 'ru k.y ✨',
        'icon': '🐇'
    },
    'rabbit_epic': {
        'name': '👑 Эпический кролик',
        'type': 'rabbit',
        'rarity': 'epic',
        'price': 500000,
        'hunger_rate': 0.6,
        'happiness_rate': 1.5,
        'income': 800,
        'income_interval': 3600,
        'evolution': None,
        'evolution_cost': 0,
        'description': 'Королевский кролик с золотой шерстью',
        'signature': 'ru k.y 👑',
        'icon': '🐇✨'
    },
    
    # Капибары
    'capybara_common': {
        'name': '🐭 Обычная капибара',
        'type': 'capybara',
        'rarity': 'common',
        'price': 75000,
        'hunger_rate': 1.2,
        'happiness_rate': 0.9,
        'income': 150,
        'income_interval': 3600,
        'evolution': 'capybara_rare',
        'evolution_cost': 150000,
        'description': 'Спокойная капибара',
        'signature': 'ru k.y 🐭',
        'icon': '🐭'
    },
    'capybara_rare': {
        'name': '✨ Редкая капибара',
        'type': 'capybara',
        'rarity': 'rare',
        'price': 250000,
        'hunger_rate': 1.0,
        'happiness_rate': 1.1,
        'income': 400,
        'income_interval': 3600,
        'evolution': 'capybara_epic',
        'evolution_cost': 400000,
        'description': 'Капибара с дружелюбным характером',
        'signature': 'ru k.y ✨',
        'icon': '🐭✨'
    },
    'capybara_epic': {
        'name': '👑 Эпическая капибара',
        'type': 'capybara',
        'rarity': 'epic',
        'price': 600000,
        'hunger_rate': 0.8,
        'happiness_rate': 1.3,
        'income': 1000,
        'income_interval': 3600,
        'evolution': None,
        'evolution_cost': 0,
        'description': 'Вожак всех капибар',
        'signature': 'ru k.y 👑',
        'icon': '🐭👑'
    },
    
    # Котики
    'cat_common': {
        'name': '🐱 Обычный котик',
        'type': 'cat',
        'rarity': 'common',
        'price': 100000,
        'hunger_rate': 0.9,
        'happiness_rate': 1.1,
        'income': 200,
        'income_interval': 3600,
        'evolution': 'cat_rare',
        'evolution_cost': 200000,
        'description': 'Игривый домашний котик',
        'signature': 'ru k.y 🐱',
        'icon': '🐱'
    },
    'cat_rare': {
        'name': '✨ Редкий котик',
        'type': 'cat',
        'rarity': 'rare',
        'price': 350000,
        'hunger_rate': 0.7,
        'happiness_rate': 1.3,
        'income': 600,
        'income_interval': 3600,
        'evolution': 'cat_epic',
        'evolution_cost': 500000,
        'description': 'Котик с породистой внешностью',
        'signature': 'ru k.y ✨',
        'icon': '🐱✨'
    },
    'cat_epic': {
        'name': '👑 Эпический котик',
        'type': 'cat',
        'rarity': 'epic',
        'price': 800000,
        'hunger_rate': 0.5,
        'happiness_rate': 1.6,
        'income': 1500,
        'income_interval': 3600,
        'evolution': None,
        'evolution_cost': 0,
        'description': 'Король всех котиков',
        'signature': 'ru k.y 👑',
        'icon': '🐱👑'
    }
}

# ====================== ДАННЫЕ БИЗНЕСА ======================
BUSINESS_DATA = {
    'kiosk': {
        'name': '🏪 Киоск',
        'price': 100000,
        'base_income': 500,
        'income_interval': 3600,
        'max_level': 10,
        'upgrade_cost': 50000,
        'upgrade_mult': 1.3,
        'description': 'Небольшой киоск с товарами',
        'signature': 'ru k.y 🏪',
        'icon': '🏪'
    },
    'cafe': {
        'name': '☕ Кафе',
        'price': 250000,
        'base_income': 1500,
        'income_interval': 3600,
        'max_level': 10,
        'upgrade_cost': 125000,
        'upgrade_mult': 1.4,
        'description': 'Уютное кафе с кофе',
        'signature': 'ru k.y ☕',
        'icon': '☕'
    },
    'restaurant': {
        'name': '🍽️ Ресторан',
        'price': 500000,
        'base_income': 3500,
        'income_interval': 3600,
        'max_level': 10,
        'upgrade_cost': 250000,
        'upgrade_mult': 1.5,
        'description': 'Элитный ресторан',
        'signature': 'ru k.y 🍽️',
        'icon': '🍽️'
    },
    'hotel': {
        'name': '🏨 Отель',
        'price': 1000000,
        'base_income': 8000,
        'income_interval': 3600,
        'max_level': 10,
        'upgrade_cost': 500000,
        'upgrade_mult': 1.6,
        'description': 'Роскошный отель',
        'signature': 'ru k.y 🏨',
        'icon': '🏨'
    }
}

# ====================== КЕЙСЫ ======================
CASES = {
    'case1': {'name': '😁 лол 😁', 'price': 3000, 'min_win': 1000, 'max_win': 5000, 'icon': '📦'},
    'case2': {'name': '🎮 лотус 🎮', 'price': 10000, 'min_win': 7500, 'max_win': 15000, 'icon': '🎮'},
    'case3': {'name': '💫 люкс кейс 💫', 'price': 50000, 'min_win': 35000, 'max_win': 65000, 'icon': '💫'},
    'case4': {'name': '💎 Платинум 💍', 'price': 200000, 'min_win': 175000, 'max_win': 250000, 'icon': '💎'},
    'case5': {'name': '💫 специальный кейс 👾', 'price': 1000000, 'min_win': 750000, 'max_win': 1250000, 'icon': '👾'},
    'case6': {'name': '🎉 ивентовый 🎊', 'price': 0, 'min_win': 12500, 'max_win': 75000, 'icon': '🎉'}
}

# ====================== ДАННЫЕ ИГР ======================
QUAK_MULTIPLIERS = {
    1: 1.2, 2: 1.5, 3: 2.0, 4: 2.5, 5: 3.0, 6: 3.5, 7: 4.0, 8: 4.5, 9: 5.0, 10: 6.0
}

BOWLING_MULTIPLIERS = {
    1: 1.1, 2: 1.3, 3: 1.6, 4: 2.0, 5: 2.5, 6: 3.0, 7: 3.5, 8: 4.0, 9: 4.5, 10: 5.0
}

ALMAZY_RATES = {
    'common': 1000,
    'rare': 5000,
    'epic': 25000,
    'legendary': 100000
}

# ====================== СИСТЕМА МЫШЕК ======================
MICE_DATA = {
    'standard': {
        'name': '💖 Мышка - стандарт 💖',
        'price': 100000,
        'total': 100,
        'sold': 0,
        'rarity': 'обычная',
        'description': '👻 Для украшения аккаунта в Kredigs bot',
        'signature': 'ru k.y 🌟',
        'version': 'стандарт',
        'income': 500,
        'income_interval': 3600,
        'icon': '🐭'
    },
    'china': {
        'name': '🤩 Мышка - чуньхао 🤩',
        'price': 500000,
        'total': 100,
        'sold': 0,
        'rarity': 'средняя',
        'description': '💖 Китайская коллекционная мышка',
        'signature': 'ru k.y 💖',
        'version': 'china',
        'income': 1000,
        'income_interval': 3600,
        'icon': '🐹'
    },
    'world': {
        'name': '🌍 Мышка - мира 🌍',
        'price': 1000000,
        'total': 100,
        'sold': 0,
        'rarity': 'Lux',
        'description': '🍦 Эксклюзивная мышка мира',
        'signature': 'ru k.y 🖊️',
        'version': 'maximum',
        'income': 5000,
        'income_interval': 3600,
        'icon': '🐼'
    }
}

# ====================== ИНИЦИАЛИЗАЦИЯ БОТА ======================
bot = telebot.TeleBot(TOKEN)

# ====================== ФУНКЦИИ ЗАГРУЗКИ/СОХРАНЕНИЯ ======================
def safe_json_load(file_path, default_value=None):
    if default_value is None:
        default_value = {}
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
                else:
                    return default_value
        except Exception as e:
            print(f"Ошибка загрузки {file_path}: {e}")
            return default_value
    return default_value

def load_data():
    global users, username_cache, promocodes, user_achievements, user_quests
    global user_cases, orders, next_order_id, cheques, jackpot, clans, businesses
    global tictactoe_games, lottery, bank_data, almazy, checks, event_data
    global tower_games, football_games, basketball_games, exchange_rates

    with data_lock:
        # Создаем пустые файлы если их нет
        json_files = [
            DATA_FILE, USERNAME_CACHE_FILE, PROMO_FILE, BUSINESS_FILE, 
            CLAN_FILE, ACHIEVEMENTS_FILE, QUESTS_FILE, EVENT_FILE, 
            CASES_FILE, ORDERS_FILE, CHEQUES_FILE, MICE_FILE, PETS_FILE,
            TICTACTOE_FILE, LOTTERY_FILE, BANK_FILE, CHECKS_FILE, ALMAZY_FILE,
            REFERRALS_FILE, ACHIEVEMENTS_LIST_FILE, ADMIN_STATS_FILE,
            'jackpot.json'
        ]
        
        for file_path in json_files:
            if not os.path.exists(file_path):
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump({}, f)

        users_data = safe_json_load(DATA_FILE, {})
        if users_data:
            users = {str(k): v for k, v in users_data.items()}
            for uid in users:
                if 'krds_balance' not in users[uid]:
                    users[uid]['krds_balance'] = 0
                if 'mice' not in users[uid]:
                    users[uid]['mice'] = {}
                if 'pets' not in users[uid]:
                    users[uid]['pets'] = {}
                if 'pet_food' not in users[uid]:
                    users[uid]['pet_food'] = 5
                if 'pet_last_feed' not in users[uid]:
                    users[uid]['pet_last_feed'] = {}
                if 'businesses' not in users[uid]:
                    users[uid]['businesses'] = {}
                if 'business_last_collect' not in users[uid]:
                    users[uid]['business_last_collect'] = {}
                if 'bank_loan' not in users[uid]:
                    users[uid]['bank_loan'] = None
                if 'bank_deposit' not in users[uid]:
                    users[uid]['bank_deposit'] = 0
                if 'deposit_time' not in users[uid]:
                    users[uid]['deposit_time'] = 0
                if 'daily_streak' not in users[uid]:
                    users[uid]['daily_streak'] = 0
                if 'last_daily' not in users[uid]:
                    users[uid]['last_daily'] = 0
                if 'game_history' not in users[uid]:
                    users[uid]['game_history'] = []
                if 'clan' not in users[uid]:
                    users[uid]['clan'] = None
                if 'referrals' not in users[uid]:
                    users[uid]['referrals'] = 0
                if 'referrer' not in users[uid]:
                    users[uid]['referrer'] = None
                if 'used_promos' not in users[uid]:
                    users[uid]['used_promos'] = []
                if 'work_count' not in users[uid]:
                    users[uid]['work_count'] = 0
                if 'almazy' not in users[uid]:
                    users[uid]['almazy'] = 0
                if 'checks' not in users[uid]:
                    users[uid]['checks'] = []
                if 'achievements' not in users[uid]:
                    users[uid]['achievements'] = []
                if 'event_points' not in users[uid]:
                    users[uid]['event_points'] = 0
                if 'tower_record' not in users[uid]:
                    users[uid]['tower_record'] = 0
                if 'football_goals' not in users[uid]:
                    users[uid]['football_goals'] = 0
                if 'basketball_goals' not in users[uid]:
                    users[uid]['basketball_goals'] = 0
                if 'total_wins' not in users[uid]:
                    users[uid]['total_wins'] = 0
                if 'total_losses' not in users[uid]:
                    users[uid]['total_losses'] = 0
                if 'games_played' not in users[uid]:
                    users[uid]['games_played'] = 0
                if 'max_win_streak' not in users[uid]:
                    users[uid]['max_win_streak'] = 0
                if 'total_lost' not in users[uid]:
                    users[uid]['total_lost'] = 0
                if 'quests_completed' not in users[uid]:
                    users[uid]['quests_completed'] = 0
                if 'last_case6_open' not in users[uid]:
                    users[uid]['last_case6_open'] = 0

        username_cache = safe_json_load(USERNAME_CACHE_FILE, {})
        promocodes = safe_json_load(PROMO_FILE, {})
        
        mice_data = safe_json_load(MICE_FILE, {})
        if mice_data and 'mice_sold' in mice_data:
            for mouse_id, data in mice_data['mice_sold'].items():
                if mouse_id in MICE_DATA:
                    MICE_DATA[mouse_id]['sold'] = data

        orders_data = safe_json_load(ORDERS_FILE, {})
        if orders_data:
            orders = orders_data.get('orders', {})
            next_order_id = orders_data.get('next_id', 1)

        cheques = safe_json_load(CHEQUES_FILE, {})
        user_achievements = safe_json_load(ACHIEVEMENTS_FILE, {})
        user_quests = safe_json_load(QUESTS_FILE, {})
        user_cases = safe_json_load(CASES_FILE, {})
        clans = safe_json_load(CLAN_FILE, {})
        businesses = safe_json_load(BUSINESS_FILE, {})
        tictactoe_games = safe_json_load(TICTACTOE_FILE, {})
        lottery = safe_json_load(LOTTERY_FILE, {'pot': 0, 'tickets': {}, 'last_win': None, 'end_time': time.time() + 86400})
        bank_data = safe_json_load(BANK_FILE, {'loans': {}, 'deposits': {}})
        almazy = safe_json_load(ALMAZY_FILE, {'users': {}, 'total': 0})
        checks = safe_json_load(CHECKS_FILE, {})
        
        tower_games = safe_json_load('tower_data.json', {})
        football_games = safe_json_load('football_data.json', {})
        basketball_games = safe_json_load('basketball_data.json', {})

        jackpot_data = safe_json_load('jackpot.json', {'total': 0})
        if jackpot_data:
            jackpot.update(jackpot_data)

        event_data = safe_json_load(EVENT_FILE, {
            'active': True,
            'participants': {},
            'leaderboard': [],
            'last_update': time.time()
        })

def save_data():
    with data_lock:
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(users, f, ensure_ascii=False, indent=2)
            with open(USERNAME_CACHE_FILE, 'w', encoding='utf-8') as f:
                json.dump(username_cache, f, ensure_ascii=False, indent=2)
            with open(PROMO_FILE, 'w', encoding='utf-8') as f:
                json.dump(promocodes, f, ensure_ascii=False, indent=2)
            with open(ACHIEVEMENTS_FILE, 'w', encoding='utf-8') as f:
                json.dump(user_achievements, f, ensure_ascii=False, indent=2)
            with open(QUESTS_FILE, 'w', encoding='utf-8') as f:
                json.dump(user_quests, f, ensure_ascii=False, indent=2)
            with open(CASES_FILE, 'w', encoding='utf-8') as f:
                json.dump(user_cases, f, ensure_ascii=False, indent=2)
            with open(CLAN_FILE, 'w', encoding='utf-8') as f:
                json.dump(clans, f, ensure_ascii=False, indent=2)
            with open(BUSINESS_FILE, 'w', encoding='utf-8') as f:
                json.dump(businesses, f, ensure_ascii=False, indent=2)
            with open(TICTACTOE_FILE, 'w', encoding='utf-8') as f:
                json.dump(tictactoe_games, f, ensure_ascii=False, indent=2)
            with open(LOTTERY_FILE, 'w', encoding='utf-8') as f:
                json.dump(lottery, f, ensure_ascii=False, indent=2)
            with open(BANK_FILE, 'w', encoding='utf-8') as f:
                json.dump(bank_data, f, ensure_ascii=False, indent=2)
            with open(ALMAZY_FILE, 'w', encoding='utf-8') as f:
                json.dump(almazy, f, ensure_ascii=False, indent=2)
            with open(CHECKS_FILE, 'w', encoding='utf-8') as f:
                json.dump(checks, f, ensure_ascii=False, indent=2)
            with open('jackpot.json', 'w', encoding='utf-8') as f:
                json.dump(jackpot, f, ensure_ascii=False, indent=2)
            with open(EVENT_FILE, 'w', encoding='utf-8') as f:
                json.dump(event_data, f, ensure_ascii=False, indent=2)
            with open('tower_data.json', 'w', encoding='utf-8') as f:
                json.dump(tower_games, f, ensure_ascii=False, indent=2)
            with open('football_data.json', 'w', encoding='utf-8') as f:
                json.dump(football_games, f, ensure_ascii=False, indent=2)
            with open('basketball_data.json', 'w', encoding='utf-8') as f:
                json.dump(basketball_games, f, ensure_ascii=False, indent=2)
            
            mice_data = {'mice_sold': {mid: MICE_DATA[mid]['sold'] for mid in MICE_DATA}}
            with open(MICE_FILE, 'w', encoding='utf-8') as f:
                json.dump(mice_data, f, ensure_ascii=False, indent=2)
            
            orders_data = {'orders': orders, 'next_id': next_order_id}
            with open(ORDERS_FILE, 'w', encoding='utf-8') as f:
                json.dump(orders_data, f, ensure_ascii=False, indent=2)
            
            with open(CHEQUES_FILE, 'w', encoding='utf-8') as f:
                json.dump(cheques, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения данных: {e}")

def get_user_lock(user_id):
    if user_id not in user_locks:
        user_locks[user_id] = RLock()
    return user_locks[user_id]

def get_user(user_id):
    user_id = str(user_id)
    with get_user_lock(user_id):
        if user_id not in users:
            users[user_id] = {
                'balance': 1000,
                'krds_balance': 0,
                'game': None,
                'referrals': 0,
                'referrer': None,
                'banned': False,
                'used_promos': [],
                'clan': None,
                'total_wins': 0,
                'total_losses': 0,
                'games_played': 0,
                'win_streak': 0,
                'max_win_streak': 0,
                'total_lost': 0,
                'quests_completed': 0,
                'event_points': 0,
                'game_history': [],
                'daily_streak': 0,
                'last_daily': 0,
                'last_case6_open': 0,
                'mice': {},
                'mice_last_collect': {},
                'pets': {},
                'pet_food': 5,
                'pet_last_feed': {},
                'businesses': {},
                'business_last_collect': {},
                'bank_loan': None,
                'bank_deposit': 0,
                'deposit_time': 0,
                'work_count': 0,
                'almazy': 0,
                'checks': [],
                'achievements': [],
                'tower_record': 0,
                'football_goals': 0,
                'basketball_goals': 0
            }
            save_data()
        return users[user_id]

def update_game_stats(user_id, won, bet, win_amount=0):
    user = get_user(user_id)
    user['games_played'] = user.get('games_played', 0) + 1
    
    if won:
        user['total_wins'] = user.get('total_wins', 0) + 1
        user['win_streak'] = user.get('win_streak', 0) + 1
        if user['win_streak'] > user.get('max_win_streak', 0):
            user['max_win_streak'] = user['win_streak']
        user['game_history'].append({
            'time': time.time(),
            'won': True,
            'bet': bet,
            'profit': win_amount - bet
        })
        
        # Проверка достижений
        check_achievements(user_id)
    else:
        user['total_losses'] = user.get('total_losses', 0) + 1
        user['win_streak'] = 0
        user['total_lost'] = user.get('total_lost', 0) + bet
        user['game_history'].append({
            'time': time.time(),
            'won': False,
            'bet': bet,
            'profit': -bet
        })
    
    # Ограничиваем историю
    if len(user['game_history']) > 50:
        user['game_history'] = user['game_history'][-50:]

def check_achievements(user_id):
    user = get_user(user_id)
    new_achievements = []
    
    # Первая победа
    if user['total_wins'] >= 1 and 'first_win' not in user['achievements']:
        user['achievements'].append('first_win')
        user['balance'] += ACHIEVEMENTS['first_win']['reward']
        new_achievements.append('first_win')
    
    # Крупный выигрыш
    for game in user['game_history']:
        if game.get('won') and game.get('profit', 0) >= 100000:
            if 'big_winner' not in user['achievements']:
                user['achievements'].append('big_winner')
                user['balance'] += ACHIEVEMENTS['big_winner']['reward']
                new_achievements.append('big_winner')
            break
    
    # Хайроллер
    for game in user['game_history']:
        if game.get('bet', 0) >= 1000000:
            if 'high_roller' not in user['achievements']:
                user['achievements'].append('high_roller')
                user['balance'] += ACHIEVEMENTS['high_roller']['reward']
                new_achievements.append('high_roller')
            break
    
    # Игровой мастер
    if user['games_played'] >= 100 and 'game_master' not in user['achievements']:
        user['achievements'].append('game_master')
        user['balance'] += ACHIEVEMENTS['game_master']['reward']
        new_achievements.append('game_master')
    
    # Удачная серия
    if user['max_win_streak'] >= 5 and 'lucky_streak' not in user['achievements']:
        user['achievements'].append('lucky_streak')
        user['balance'] += ACHIEVEMENTS['lucky_streak']['reward']
        new_achievements.append('lucky_streak')
    
    # Миллионер
    if user['balance'] >= 1000000 and 'millionaire' not in user['achievements']:
        user['achievements'].append('millionaire')
        user['balance'] += ACHIEVEMENTS['millionaire']['reward']
        new_achievements.append('millionaire')
    
    # Реферальный мастер
    if user['referrals'] >= 10 and 'referral_master' not in user['achievements']:
        user['achievements'].append('referral_master')
        user['balance'] += ACHIEVEMENTS['referral_master']['reward']
        new_achievements.append('referral_master')
    
    # Бизнес-магнат
    if len(user.get('businesses', {})) >= 5 and 'business_tycoon' not in user['achievements']:
        user['achievements'].append('business_tycoon')
        user['balance'] += ACHIEVEMENTS['business_tycoon']['reward']
        new_achievements.append('business_tycoon')
    
    # Коллекционер
    if len(user.get('pets', {})) >= len(PETS_DATA) and 'pet_collector' not in user['achievements']:
        user['achievements'].append('pet_collector')
        user['balance'] += ACHIEVEMENTS['pet_collector']['reward']
        new_achievements.append('pet_collector')
    
    # Покоритель башни
    if user.get('tower_record', 0) >= 10 and 'tower_climber' not in user['achievements']:
        user['achievements'].append('tower_climber')
        user['balance'] += ACHIEVEMENTS['tower_climber']['reward']
        new_achievements.append('tower_climber')
    
    # Футбольная звезда
    if user.get('football_goals', 0) >= 10 and 'football_star' not in user['achievements']:
        user['achievements'].append('football_star')
        user['balance'] += ACHIEVEMENTS['football_star']['reward']
        new_achievements.append('football_star')
    
    # Баскетбольный ас
    if user.get('basketball_goals', 0) >= 10 and 'basketball_ace' not in user['achievements']:
        user['achievements'].append('basketball_ace')
        user['balance'] += ACHIEVEMENTS['basketball_ace']['reward']
        new_achievements.append('basketball_ace')
    
    if new_achievements:
        save_data()
    
    return new_achievements

def is_banned(user_id):
    user = get_user(user_id)
    return user.get('banned', False)

def is_admin(user_id):
    return str(user_id) in admin_users

def update_username_cache(user_id, username):
    if username:
        with data_lock:
            username_cache[username.lower()] = str(user_id)
            save_data()

def parse_bet(bet_str):
    try:
        bet_str = bet_str.lower().strip()
        if 'кк' in bet_str:
            bet_str = bet_str.replace('кк', '')
            if bet_str == '':
                bet_str = '1'
            return int(float(bet_str) * 1000000)
        elif 'к' in bet_str:
            bet_str = bet_str.replace('к', '')
            if bet_str == '':
                bet_str = '1'
            return int(float(bet_str) * 1000)
        else:
            return int(bet_str)
    except:
        return None

def format_number(num):
    if num >= 1000000:
        return f"{num/1000000:.1f}М"
    elif num >= 1000:
        return f"{num/1000:.1f}К"
    return str(num)

def format_time(seconds):
    if seconds < 60:
        return f"{int(seconds)} сек"
    elif seconds < 3600:
        return f"{int(seconds/60)} мин"
    elif seconds < 86400:
        return f"{int(seconds/3600)} ч"
    else:
        return f"{int(seconds/86400)} д"

def check_bet(user_id, bet):
    user = get_user(user_id)
    if bet > MAX_BET:
        return False, f"❌ Максимальная ставка: {format_number(MAX_BET)} кредиксов!"
    if bet > user.get('balance', 0):
        return False, f"❌ Недостаточно средств! Твой баланс: {format_number(user.get('balance', 0))}"
    if bet <= 0:
        return False, "❌ Ставка должна быть положительной!"
    return True, "OK"

# ====================== РЕФЕРАЛЬНАЯ СИСТЕМА ======================
@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = str(message.from_user.id)
    username = message.from_user.username
    if username:
        update_username_cache(user_id, username)
    
    user = get_user(user_id)
    
    # Проверка на реферала
    args = message.text.split()
    if len(args) > 1:
        referrer_id = args[1]
        if referrer_id != user_id and user.get('referrer') is None:
            referrer = get_user(referrer_id)
            if referrer:
                with get_user_lock(user_id), get_user_lock(referrer_id):
                    user['referrer'] = referrer_id
                    referrer['referrals'] = referrer.get('referrals', 0) + 1
                    referrer['balance'] += 35000  # Бонус за реферала
                    user['balance'] += 15000  # Бонус новому пользователю
                    save_data()
                
                try:
                    bot.send_message(int(referrer_id), 
                        f"🎉 ** НОВЫЙ РЕФЕРАЛ! ** 🎉\n\n"
                        f"👤 Пользователь @{username or 'Игрок'} присоединился по твоей ссылке!\n"
                        f"💰 Ты получил: +35,000 кредиксов\n"
                        f"💸 Новый баланс: {format_number(referrer['balance'])}")
                except:
                    pass
    
    text = (
        f"👋 ** ДОБРО ПОЖАЛОВАТЬ! ** 👋\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Твой баланс: {format_number(user['balance'])} кредиксов\n"
        f"💎 KRDS: {user['krds_balance']}\n"
        f"👥 Рефералов: {user.get('referrals', 0)}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📋 Доступные команды:\n"
        f"  • помощь - список всех команд\n"
        f"  • б - баланс\n"
        f"  • профиль - твой профиль\n"
        f"  • донат - информация о донате\n"
        f"  • рефералы - реферальная система\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 👋"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'рефералы' and not message.text.startswith('/'))
def referrals_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    referral_link = f"https://t.me/{(await bot.get_me()).username}?start={user_id}"
    
    text = (
        f"👥 ** РЕФЕРАЛЬНАЯ СИСТЕМА ** 👥\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📊 Твоя статистика:\n"
        f"  • Приглашено: {user.get('referrals', 0)} чел.\n"
        f"  • Заработано: {format_number(user.get('referrals', 0) * 35000)} кредиксов\n\n"
        f"🎁 Награды:\n"
        f"  • За каждого друга: 35,000 кредиксов\n"
        f"  • Другу: 15,000 кредиксов\n\n"
        f"🔗 Твоя реферальная ссылка:\n"
        f"{referral_link}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 👥"
    )
    bot.send_message(message.chat.id, text)

# ====================== ПРОФИЛЬ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'профиль' and not message.text.startswith('/'))
def profile_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    username = message.from_user.username or "Нет юзернейма"
    
    # Статистика игр
    games_played = user.get('games_played', 0)
    wins = user.get('total_wins', 0)
    winrate = (wins / games_played * 100) if games_played > 0 else 0
    
    # Достижения
    achievements_count = len(user.get('achievements', []))
    
    text = (
        f"👤 ** ПРОФИЛЬ ИГРОКА ** 👤\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🆔 ID: {user_id}\n"
        f"📛 Юзернейм: @{username}\n\n"
        f"💰 ** БАЛАНС **\n"
        f"  • Кредиксы: {format_number(user['balance'])}\n"
        f"  • KRDS: {user['krds_balance']}\n"
        f"  • Алмазы: {user.get('almazy', 0)}\n\n"
        f"📊 ** СТАТИСТИКА **\n"
        f"  • Игр сыграно: {games_played}\n"
        f"  • Побед: {wins}\n"
        f"  • Поражений: {user.get('total_losses', 0)}\n"
        f"  • Винрейт: {winrate:.1f}%\n"
        f"  • Макс. стрик: {user.get('max_win_streak', 0)}\n"
        f"  • Рефералов: {user.get('referrals', 0)}\n\n"
        f"🏆 ** ДОСТИЖЕНИЯ **\n"
        f"  • Получено: {achievements_count}/{len(ACHIEVEMENTS)}\n"
        f"  • достижения - список достижений\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 👤"
    )
    bot.send_message(message.chat.id, text)

# ====================== ДОСТИЖЕНИЯ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'достижения' and not message.text.startswith('/'))
def achievements_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    user_achs = user.get('achievements', [])
    
    text = "🏆 ** ДОСТИЖЕНИЯ ** 🏆\n\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for ach_id, ach_data in ACHIEVEMENTS.items():
        status = "✅" if ach_id in user_achs else "❌"
        text += (
            f"{status} {ach_data['icon']} **{ach_data['name']}**\n"
            f"  • {ach_data['desc']}\n"
            f"  • Награда: +{format_number(ach_data['reward'])}\n\n"
        )
    
    text += "━━━━━━━━━━━━━━━━━━━━━━\nru k.y 🏆"
    bot.send_message(message.chat.id, text)

# ====================== ОБМЕННИК ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'обменник' and not message.text.startswith('/'))
def exchange_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    
    text = (
        f"💱 ** ОБМЕННИК ВАЛЮТ ** 💱\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📊 ** ТЕКУЩИЙ КУРС **\n\n"
        f"KRDS → Кредиксы: 1 KRDS = {format_number(exchange_rates['krds_to_credits'])} кредиксов\n"
        f"Кредиксы → KRDS: {format_number(exchange_rates['credits_to_krds'])} кредиксов = 1 KRDS\n\n"
        f"💰 ** ТВОИ СРЕДСТВА **\n"
        f"  • Кредиксы: {format_number(user['balance'])}\n"
        f"  • KRDS: {user['krds_balance']}\n\n"
        f"📋 ** КОМАНДЫ **\n"
        f"  /обменять_крдс [количество] - обменять KRDS на кредиксы\n"
        f"  /купить_крдс [количество] - купить KRDS за кредиксы\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 💱"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['обменять_крдс'])
def exchange_krds_to_credits(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /обменять_крдс [количество]")
        return
    
    try:
        amount = int(args[1])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Количество должно быть положительным!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите число!")
        return
    
    user = get_user(user_id)
    
    if user['krds_balance'] < amount:
        bot.send_message(message.chat.id, f"❌ У тебя только {user['krds_balance']} KRDS!")
        return
    
    credits = amount * exchange_rates['krds_to_credits']
    
    with get_user_lock(user_id):
        user['krds_balance'] -= amount
        user['balance'] += credits
        save_data()
    
    text = (
        f"✅ ** ОБМЕН ВЫПОЛНЕН! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💱 Обменяно: {amount} KRDS → {format_number(credits)} кредиксов\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Новый баланс: {format_number(user['balance'])}\n"
        f"💎 Осталось KRDS: {user['krds_balance']}\n"
        f"ru k.y ✅"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['купить_крдс'])
def buy_krds(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /купить_крдс [количество]")
        return
    
    try:
        amount = int(args[1])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Количество должно быть положительным!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите число!")
        return
    
    user = get_user(user_id)
    cost = amount * exchange_rates['credits_to_krds']
    
    if user['balance'] < cost:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств! Нужно: {format_number(cost)}")
        return
    
    with get_user_lock(user_id):
        user['balance'] -= cost
        user['krds_balance'] += amount
        save_data()
    
    text = (
        f"✅ ** ПОКУПКА KRDS! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💱 Куплено: {amount} KRDS\n"
        f"💰 Потрачено: {format_number(cost)} кредиксов\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Новый баланс: {format_number(user['balance'])}\n"
        f"💎 KRDS: {user['krds_balance']}\n"
        f"ru k.y ✅"
    )
    bot.send_message(message.chat.id, text)

# ====================== ИГРА ФУТБОЛ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('футбол') and not message.text.startswith('/'))
def football_game(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: футбол [ставка]")
        return
    
    bet = parse_bet(args[1])
    if bet is None:
        bot.send_message(message.chat.id, "❌ Неверный формат ставки.")
        return
    
    check, msg = check_bet(user_id, bet)
    if not check:
        bot.send_message(message.chat.id, msg)
        return
    
    user = get_user(user_id)
    
    if user.get('game') is not None:
        bot.send_message(message.chat.id, "❌ У тебя уже есть активная игра!")
        return
    
    with get_user_lock(user_id):
        user['balance'] -= bet
        user['game'] = {
            'type': 'football',
            'bet': bet,
            'stage': 'playing'
        }
        save_data()
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("⚽ ГОЛ!", callback_data=f"football_goal_{bet}"),
        types.InlineKeyboardButton("🚫 МИМО", callback_data=f"football_miss_{bet}")
    )
    
    bot.send_message(
        message.chat.id,
        f"⚽ ** ФУТБОЛ ** ⚽\n\n"
        f"Ставка: {format_number(bet)} кредиксов\n"
        f"Множитель за гол: x2\n\n"
        f"Бей по воротам!",
        reply_markup=markup
    )

# ====================== ИГРА БАСКЕТБОЛ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('баскетбол') and not message.text.startswith('/'))
def basketball_game(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: баскетбол [ставка]")
        return
    
    bet = parse_bet(args[1])
    if bet is None:
        bot.send_message(message.chat.id, "❌ Неверный формат ставки.")
        return
    
    check, msg = check_bet(user_id, bet)
    if not check:
        bot.send_message(message.chat.id, msg)
        return
    
    user = get_user(user_id)
    
    if user.get('game') is not None:
        bot.send_message(message.chat.id, "❌ У тебя уже есть активная игра!")
        return
    
    with get_user_lock(user_id):
        user['balance'] -= bet
        user['game'] = {
            'type': 'basketball',
            'bet': bet,
            'stage': 'playing'
        }
        save_data()
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🏀 ГОЛ!", callback_data=f"basketball_goal_{bet}"),
        types.InlineKeyboardButton("🚫 МИМО", callback_data=f"basketball_miss_{bet}")
    )
    
    bot.send_message(
        message.chat.id,
        f"🏀 ** БАСКЕТБОЛ ** 🏀\n\n"
        f"Ставка: {format_number(bet)} кредиксов\n"
        f"Множитель за гол: x2.5\n\n"
        f"Бросай мяч!",
        reply_markup=markup
    )

# ====================== ИГРА БАШНЯ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('башня') and not message.text.startswith('/'))
def tower_game(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 3:
        bot.send_message(message.chat.id, "❌ Использование: башня [ставка] [сложность 1-5]")
        return
    
    bet = parse_bet(args[1])
    if bet is None:
        bot.send_message(message.chat.id, "❌ Неверный формат ставки.")
        return
    
    try:
        difficulty = int(args[2])
        if difficulty < 1 or difficulty > 5:
            bot.send_message(message.chat.id, "❌ Сложность должна быть от 1 до 5!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Неверный формат сложности.")
        return
    
    check, msg = check_bet(user_id, bet)
    if not check:
        bot.send_message(message.chat.id, msg)
        return
    
    user = get_user(user_id)
    
    if user.get('game') is not None:
        bot.send_message(message.chat.id, "❌ У тебя уже есть активная игра!")
        return
    
    # Множители для башни
    tower_multipliers = {
        1: [1.1, 1.2, 1.3, 1.5, 1.8, 2.2, 2.7, 3.3, 4.0, 5.0],
        2: [1.2, 1.4, 1.7, 2.1, 2.6, 3.2, 4.0, 5.0, 6.2, 7.8],
        3: [1.3, 1.6, 2.0, 2.5, 3.2, 4.0, 5.1, 6.4, 8.0, 10.0],
        4: [1.4, 1.8, 2.3, 3.0, 3.9, 5.0, 6.5, 8.4, 10.9, 14.2],
        5: [1.5, 2.0, 2.7, 3.6, 4.9, 6.6, 8.9, 12.0, 16.2, 21.9]
    }
    
    with get_user_lock(user_id):
        user['balance'] -= bet
        user['game'] = {
            'type': 'tower',
            'bet': bet,
            'difficulty': difficulty,
            'stage': 'playing',
            'level': 0,
            'multipliers': tower_multipliers[difficulty]
        }
        save_data()
    
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("⬆️ ВЗОЙТИ", callback_data="tower_up"),
        types.InlineKeyboardButton("💰 ЗАБРАТЬ", callback_data="tower_take")
    )
    
    bot.send_message(
        message.chat.id,
        f"🗼 ** БАШНЯ ** 🗼\n\n"
        f"Ставка: {format_number(bet)}\n"
        f"Сложность: {difficulty}/5\n"
        f"Этаж: 0/10\n"
        f"Множитель: x1.0\n"
        f"Забрать: {format_number(bet)}\n\n"
        f"Рискни и поднимись выше!",
        reply_markup=markup
    )

# ====================== ЭВЕНТ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'эвент' and not message.text.startswith('/'))
def event_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    if not event_data.get('active', True):
        bot.send_message(message.chat.id, "❌ Эвент завершён!")
        return
    
    user = get_user(user_id)
    points = user.get('event_points', 0)
    
    # Топ-10 участников
    sorted_participants = sorted(event_data['participants'].items(), key=lambda x: x[1], reverse=True)[:10]
    
    text = (
        f"🎉 ** ЭВЕНТ В ЧЕСТЬ ОТКРЫТИЯ! ** 🎉\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📅 Период: 7 дней\n"
        f"💰 Призовой фонд: 5,000,000 кредиксов\n\n"
        f"📊 Твои очки: {points}\n\n"
        f"🏆 ** ТОП-10 УЧАСТНИКОВ **\n"
    )
    
    for i, (uid, pts) in enumerate(sorted_participants, 1):
        try:
            user_info = bot.get_chat(int(uid))
            name = user_info.first_name
        except:
            name = f"Участник {i}"
        text += f"  {i}. {name} - {pts} очков\n"
    
    text += (
        f"\n🎁 ** НАГРАДЫ **\n"
        f"  1 место: 2,000,000 кредиксов + 💎 500 алмазов\n"
        f"  2 место: 1,500,000 кредиксов + 💎 300 алмазов\n"
        f"  3 место: 1,000,000 кредиксов + 💎 200 алмазов\n"
        f"  4-10 место: 500,000 кредиксов + 💎 100 алмазов\n\n"
        f"📋 Очки можно получить за игры!\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 🎉"
    )
    bot.send_message(message.chat.id, text)

def add_event_points(user_id, points):
    if event_data.get('active', True):
        user = get_user(user_id)
        user['event_points'] = user.get('event_points', 0) + points
        event_data['participants'][user_id] = user['event_points']
        
        # Обновляем лидерборд
        event_data['leaderboard'] = sorted(event_data['participants'].items(), key=lambda x: x[1], reverse=True)[:10]
        event_data['last_update'] = time.time()
        save_data()

# ====================== АДМИН ПАНЕЛЬ ======================
@bot.message_handler(commands=['admin'])
def admin_command(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    text = (
        f"👑 ** АДМИН ПАНЕЛЬ ** 👑\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📊 ** СТАТИСТИКА **\n"
        f"  /admin_stats - статистика бота\n\n"
        f"👤 ** УПРАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯМИ **\n"
        f"  /ban [id] - забанить пользователя\n"
        f"  /unban [id] - разбанить\n"
        f"  /give [id] [сумма] - выдать кредиксы\n"
        f"  /take [id] [сумма] - забрать кредиксы\n"
        f"  /setbalance [id] [сумма] - установить баланс\n"
        f"  /givekrds [id] [сумма] - выдать KRDS\n"
        f"  /givealmazy [id] [сумма] - выдать алмазы\n\n"
        f"🎁 ** ПРОМОКОДЫ **\n"
        f"  /create_promo [код] [сумма] [кол-во] [текст] - создать промо\n"
        f"  /delete_promo [код] - удалить промо\n"
        f"  /promo_list - список промокодов\n\n"
        f"🎮 ** УПРАВЛЕНИЕ ИГРАМИ **\n"
        f"  /set_multiplier [игра] [множитель] - установить множитель\n"
        f"  /set_max_bet [сумма] - макс. ставка\n\n"
        f"🎉 ** ЭВЕНТ **\n"
        f"  /event_start - запустить эвент\n"
        f"  /event_end - завершить эвент\n"
        f"  /event_rewards - выдать награды\n\n"
        f"💾 ** СИСТЕМА **\n"
        f"  /save - сохранить данные\n"
        f"  /load - загрузить данные\n"
        f"  /restart - перезапустить бота\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 👑"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['admin_stats'])
def admin_stats(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    total_users = len(users)
    total_balance = sum(u.get('balance', 0) for u in users.values())
    total_krds = sum(u.get('krds_balance', 0) for u in users.values())
    total_almazy = sum(u.get('almazy', 0) for u in users.values())
    total_games = sum(u.get('games_played', 0) for u in users.values())
    active_games = sum(1 for u in users.values() if u.get('game') is not None)
    
    # Активные игры
    games_count = {
        'coinflip': 0,
        'quak': 0,
        'bowling': 0,
        'mines': 0,
        'tictactoe': 0,
        'football': 0,
        'basketball': 0,
        'tower': 0
    }
    
    for u in users.values():
        if u.get('game'):
            game_type = u['game'].get('type')
            if game_type in games_count:
                games_count[game_type] += 1
    
    text = (
        f"📊 ** СТАТИСТИКА БОТА ** 📊\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👥 ** ПОЛЬЗОВАТЕЛИ **\n"
        f"  • Всего: {total_users}\n"
        f"  • В игре: {active_games}\n\n"
        f"💰 ** ЭКОНОМИКА **\n"
        f"  • Всего кредиксов: {format_number(total_balance)}\n"
        f"  • Всего KRDS: {total_krds}\n"
        f"  • Всего алмазов: {total_almazy}\n\n"
        f"🎮 ** ИГРЫ **\n"
        f"  • Всего сыграно: {total_games}\n"
        f"  • Активные игры:\n"
    )
    
    for game, count in games_count.items():
        if count > 0:
            text += f"    - {game}: {count}\n"
    
    text += f"\n━━━━━━━━━━━━━━━━━━━━━━\nru k.y 📊"
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['create_promo'])
def create_promo(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    args = message.text.split(maxsplit=3)
    if len(args) < 4:
        bot.send_message(message.chat.id, 
            "❌ Использование: /create_promo [код] [сумма] [кол-во] [текст]")
        return
    
    code = args[1].upper()
    try:
        amount = int(args[2])
        uses = int(args[3])
        text = args[4] if len(args) > 4 else f"🎁 Промокод на {format_number(amount)} кредиксов!"
    except ValueError:
        bot.send_message(message.chat.id, "❌ Неверный формат суммы или количества!")
        return
    
    promocodes[code] = {
        'amount': amount,
        'uses_left': uses,
        'created_by': user_id,
        'created_at': time.time(),
        'text': text
    }
    save_data()
    
    bot.send_message(message.chat.id, 
        f"✅ Промокод {code} создан!\n"
        f"💰 Сумма: {format_number(amount)}\n"
        f"🎫 Осталось активаций: {uses}\n"
        f"📝 Текст: {text}")

@bot.message_handler(commands=['delete_promo'])
def delete_promo(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /delete_promo [код]")
        return
    
    code = args[1].upper()
    if code in promocodes:
        del promocodes[code]
        save_data()
        bot.send_message(message.chat.id, f"✅ Промокод {code} удалён!")
    else:
        bot.send_message(message.chat.id, "❌ Промокод не найден!")

@bot.message_handler(commands=['promo_list'])
def promo_list(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    if not promocodes:
        bot.send_message(message.chat.id, "📋 Нет активных промокодов.")
        return
    
    text = "📋 ** СПИСОК ПРОМОКОДОВ ** 📋\n\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for code, data in promocodes.items():
        text += (
            f"🎫 Код: {code}\n"
            f"💰 Сумма: {format_number(data['amount'])}\n"
            f"🎫 Осталось: {data['uses_left']}\n"
            f"📝 Текст: {data.get('text', 'Без текста')}\n\n"
        )
    
    text += "━━━━━━━━━━━━━━━━━━━━━━\nru k.y 📋"
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['ban'])
def ban_user(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /ban [id]")
        return
    
    target_id = args[1]
    user = get_user(target_id)
    user['banned'] = True
    save_data()
    
    bot.send_message(message.chat.id, f"✅ Пользователь {target_id} забанен!")

@bot.message_handler(commands=['unban'])
def unban_user(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /unban [id]")
        return
    
    target_id = args[1]
    user = get_user(target_id)
    user['banned'] = False
    save_data()
    
    bot.send_message(message.chat.id, f"✅ Пользователь {target_id} разбанен!")

@bot.message_handler(commands=['give'])
def give_money(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    args = message.text.split()
    if len(args) != 3:
        bot.send_message(message.chat.id, "❌ Использование: /give [id] [сумма]")
        return
    
    target_id = args[1]
    try:
        amount = int(args[2])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Неверный формат суммы!")
        return
    
    user = get_user(target_id)
    with get_user_lock(target_id):
        user['balance'] += amount
        save_data()
    
    bot.send_message(message.chat.id, 
        f"✅ Пользователю {target_id} выдано {format_number(amount)} кредиксов!")

@bot.message_handler(commands=['take'])
def take_money(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    args = message.text.split()
    if len(args) != 3:
        bot.send_message(message.chat.id, "❌ Использование: /take [id] [сумма]")
        return
    
    target_id = args[1]
    try:
        amount = int(args[2])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Неверный формат суммы!")
        return
    
    user = get_user(target_id)
    if user['balance'] < amount:
        bot.send_message(message.chat.id, f"❌ У пользователя только {format_number(user['balance'])}!")
        return
    
    with get_user_lock(target_id):
        user['balance'] -= amount
        save_data()
    
    bot.send_message(message.chat.id, 
        f"✅ У пользователя {target_id} забрано {format_number(amount)} кредиксов!")

@bot.message_handler(commands=['setbalance'])
def set_balance(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    args = message.text.split()
    if len(args) != 3:
        bot.send_message(message.chat.id, "❌ Использование: /setbalance [id] [сумма]")
        return
    
    target_id = args[1]
    try:
        amount = int(args[2])
        if amount < 0:
            bot.send_message(message.chat.id, "❌ Сумма не может быть отрицательной!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Неверный формат суммы!")
        return
    
    user = get_user(target_id)
    with get_user_lock(target_id):
        user['balance'] = amount
        save_data()
    
    bot.send_message(message.chat.id, 
        f"✅ Баланс пользователя {target_id} установлен на {format_number(amount)}!")

@bot.message_handler(commands=['givekrds'])
def give_krds(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    args = message.text.split()
    if len(args) != 3:
        bot.send_message(message.chat.id, "❌ Использование: /givekrds [id] [сумма]")
        return
    
    target_id = args[1]
    try:
        amount = int(args[2])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Неверный формат суммы!")
        return
    
    user = get_user(target_id)
    with get_user_lock(target_id):
        user['krds_balance'] += amount
        save_data()
    
    bot.send_message(message.chat.id, 
        f"✅ Пользователю {target_id} выдано {amount} KRDS!")

@bot.message_handler(commands=['givealmazy'])
def give_almazy(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    args = message.text.split()
    if len(args) != 3:
        bot.send_message(message.chat.id, "❌ Использование: /givealmazy [id] [сумма]")
        return
    
    target_id = args[1]
    try:
        amount = int(args[2])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Неверный формат суммы!")
        return
    
    user = get_user(target_id)
    with get_user_lock(target_id):
        user['almazy'] += amount
        save_data()
    
    bot.send_message(message.chat.id, 
        f"✅ Пользователю {target_id} выдано {amount} алмазов!")

@bot.message_handler(commands=['event_start'])
def event_start(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    event_data['active'] = True
    event_data['participants'] = {}
    event_data['leaderboard'] = []
    event_data['last_update'] = time.time()
    save_data()
    
    bot.send_message(message.chat.id, "✅ Эвент запущен!")
    
    # Рассылка всем пользователям
    for uid in users:
        try:
            bot.send_message(int(uid), 
                "🎉 ** ЭВЕНТ ОТКРЫТИЯ НАЧАЛСЯ! ** 🎉\n\n"
                "Играй в игры и зарабатывай очки!\n"
                "Топ-10 получат огромные призы!\n"
                "Подробнее: эвент")
        except:
            pass

@bot.message_handler(commands=['event_end'])
def event_end(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    event_data['active'] = False
    save_data()
    
    bot.send_message(message.chat.id, "✅ Эвент завершён!")

@bot.message_handler(commands=['event_rewards'])
def event_rewards(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    sorted_participants = sorted(event_data['participants'].items(), key=lambda x: x[1], reverse=True)[:10]
    
    rewards = [
        {'credits': 2000000, 'almazy': 500},
        {'credits': 1500000, 'almazy': 300},
        {'credits': 1000000, 'almazy': 200},
        {'credits': 500000, 'almazy': 100},
        {'credits': 500000, 'almazy': 100},
        {'credits': 500000, 'almazy': 100},
        {'credits': 500000, 'almazy': 100},
        {'credits': 500000, 'almazy': 100},
        {'credits': 500000, 'almazy': 100},
        {'credits': 500000, 'almazy': 100}
    ]
    
    for i, (uid, points) in enumerate(sorted_participants):
        if i < 10:
            user = get_user(uid)
            with get_user_lock(uid):
                user['balance'] += rewards[i]['credits']
                user['almazy'] += rewards[i]['almazy']
                save_data()
            
            try:
                bot.send_message(int(uid),
                    f"🎉 ** ТЫ В ТОП-10 ЭВЕНТА! ** 🎉\n\n"
                    f"🏆 Место: {i+1}\n"
                    f"💰 Награда: +{format_number(rewards[i]['credits'])} кредиксов\n"
                    f"💎 Алмазы: +{rewards[i]['almazy']}\n\n"
                    f"Поздравляем!")
            except:
                pass
    
    bot.send_message(message.chat.id, "✅ Награды выданы!")

@bot.message_handler(commands=['save'])
def save_command(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    save_data()
    bot.send_message(message.chat.id, "✅ Данные сохранены!")

@bot.message_handler(commands=['load'])
def load_command(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    load_data()
    bot.send_message(message.chat.id, "✅ Данные загружены!")

@bot.message_handler(commands=['restart'])
def restart_command(message):
    user_id = str(message.from_user.id)
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "⛔ Доступ запрещён!")
        return
    
    bot.send_message(message.chat.id, "🔄 Перезапуск бота...")
    save_data()
    cleanup_all_timers()
    os.execl(sys.executable, sys.executable, *sys.argv)

# ====================== АКТИВАЦИЯ ПРОМОКОДА ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('промо') and not message.text.startswith('/'))
def use_promo(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: промо [код]")
        return
    
    code = args[1].upper()
    user = get_user(user_id)
    
    if code not in promocodes:
        bot.send_message(message.chat.id, "❌ Промокод не найден!")
        return
    
    promo = promocodes[code]
    
    if promo['uses_left'] <= 0:
        bot.send_message(message.chat.id, "❌ Промокод уже использован!")
        return
    
    if code in user.get('used_promos', []):
        bot.send_message(message.chat.id, "❌ Ты уже использовал этот промокод!")
        return
    
    with get_user_lock(user_id):
        user['balance'] += promo['amount']
        if 'used_promos' not in user:
            user['used_promos'] = []
        user['used_promos'].append(code)
        promo['uses_left'] -= 1
        save_data()
    
    text = (
        f"🎁 ** ПРОМОКОД АКТИВИРОВАН! ** 🎁\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{promo.get('text', f'Ты получил {format_number(promo["amount"])} кредиксов!')}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 🎁"
    )
    bot.send_message(message.chat.id, text)

# ====================== ОБРАБОТЧИКИ БЕЗ СЛЭША ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'б' and not message.text.startswith('/'))
def quick_balance(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    text = (
        f"💰 ** БАЛАНС ** 💰\n\n"
        f"💸 Кредиксы: {format_number(user['balance'])}\n"
        f"💎 KRDS: {user['krds_balance']}\n"
        f"💎 Алмазы: {user.get('almazy', 0)}\n"
        f"🐭 Мышки: {sum(user.get('mice', {}).values())} шт.\n"
        f"🐾 Питомцы: {len(user.get('pets', {}))} шт.\n"
        f"ru k.y 💰"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'донат' and not message.text.startswith('/'))
def donate_button(message):
    text = (
        "💲 ** ДОНАТ ** 💲\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "💎 Для того чтобы приобрести KRDS напиши @sell_krds\n"
        "5 krds = 1 stars\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "ru k.y 💲"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'помощь' and not message.text.startswith('/'))
def quick_help(message):
    if is_banned(str(message.from_user.id)):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    text = (
        "📚 ** ПОМОЩЬ ПО БОТУ ** 📚\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🎮 ** ИГРЫ **\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🎲 орёл [ставка] - орёл/решка\n"
        "🐸 квак [ставка] - игра КВАК\n"
        "🎳 боулинг [ставка] - Боулинг\n"
        "💣 мины [ставка] - игра Мины\n"
        "⭕ крестики [@ник] [ставка] - Крестики-нолики\n"
        "⚽ футбол [ставка] - Футбол\n"
        "🏀 баскетбол [ставка] - Баскетбол\n"
        "🗼 башня [ставка] [сложность] - Башня\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "💼 ** ЭКОНОМИКА **\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🏦 банк - банковские операции\n"
        "📱 телефон - микрозаймы\n"
        "🏪 бизнес - управление бизнесом\n"
        "🐾 питомцы - твои питомцы\n"
        "🏰 клан - система кланов\n"
        "💱 обменник - обмен валют\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🎁 ** БОНУСЫ **\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "📅 ежедневно - ежедневный бонус\n"
        "🎰 лотерея - купить билет лотереи\n"
        "📦 кейсы - открыть кейсы\n"
        "💰 чек [сумма] - создать чек\n"
        "📖 чековая [код] - активировать чек\n"
        "🎫 промо [код] - активировать промокод\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "👤 ** ПРОФИЛЬ **\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "👤 профиль - твой профиль\n"
        "🏆 достижения - список достижений\n"
        "👥 рефералы - реферальная система\n"
        "🎉 эвент - информация об эвенте\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "ru k.y 📚"
    )
    bot.send_message(message.chat.id, text)

# ====================== ИГРА ОРЁЛ/РЕШКА ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('орёл') and not message.text.startswith('/'))
def coinflip_game(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: орёл [ставка]")
        return
    
    bet = parse_bet(args[1])
    if bet is None:
        bot.send_message(message.chat.id, "❌ Неверный формат ставки.")
        return
    
    check, msg = check_bet(user_id, bet)
    if not check:
        bot.send_message(message.chat.id, msg)
        return
    
    if get_user(user_id).get('game') is not None:
        bot.send_message(message.chat.id, "❌ У тебя уже есть активная игра!")
        return
    
    user = get_user(user_id)
    
    with get_user_lock(user_id):
        user['balance'] -= bet
        user['game'] = {
            'type': 'coinflip',
            'bet': bet
        }
        save_data()
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🦅 Орёл", callback_data=f"coin_orel_{bet}"),
        types.InlineKeyboardButton("💀 Решка", callback_data=f"coin_reshka_{bet}")
    )
    
    bot.send_message(
        message.chat.id,
        f"🪙 ** ОРЁЛ/РЕШКА ** 🪙\n\n"
        f"Ставка: {format_number(bet)} кредиксов\n"
        f"Множитель: x2\n\n"
        f"Выбери сторону:",
        reply_markup=markup
    )

# ====================== ИГРА КВАК ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('квак') and not message.text.startswith('/'))
def quak_game(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: квак [ставка]")
        return
    
    bet = parse_bet(args[1])
    if bet is None:
        bot.send_message(message.chat.id, "❌ Неверный формат ставки.")
        return
    
    check, msg = check_bet(user_id, bet)
    if not check:
        bot.send_message(message.chat.id, msg)
        return
    
    user = get_user(user_id)
    
    with get_user_lock(user_id):
        user['balance'] -= bet
        user['game'] = {
            'type': 'quak',
            'bet': bet,
            'stage': 'playing',
            'level': 1
        }
        save_data()
    
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("🐸 КВАК!", callback_data="quak_next"),
        types.InlineKeyboardButton("💰 Забрать", callback_data="quak_take")
    )
    
    bot.send_message(
        message.chat.id,
        f"🐸 ** КВАК ** 🐸\n\n"
        f"Уровень: 1/10\n"
        f"Множитель: x{QUAK_MULTIPLIERS[1]}\n"
        f"Забрать сейчас: {format_number(int(bet * QUAK_MULTIPLIERS[1]))}\n\n"
        f"Жми КВАК!",
        reply_markup=markup
    )

# ====================== ИГРА БОУЛИНГ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('боулинг') and not message.text.startswith('/'))
def bowling_game(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: боулинг [ставка]")
        return
    
    bet = parse_bet(args[1])
    if bet is None:
        bot.send_message(message.chat.id, "❌ Неверный формат ставки.")
        return
    
    check, msg = check_bet(user_id, bet)
    if not check:
        bot.send_message(message.chat.id, msg)
        return
    
    user = get_user(user_id)
    
    with get_user_lock(user_id):
        user['balance'] -= bet
        # Генерируем результат
        pins = random.randint(0, 10)
        add_event_points(user_id, pins)  # Добавляем очки эвента
        
        if pins == 10:
            win_amount = int(bet * 3)
            user['balance'] += win_amount
            update_game_stats(user_id, True, bet, win_amount)
            text = (
                f"🎳 ** БОУЛИНГ ** 🎳\n\n"
                f"🎉 СТРАЙК! Все 10 кегль сбиты!\n\n"
                f"✅ ВЫИГРЫШ: x3\n"
                f"💰 +{format_number(win_amount)} кредиксов\n"
                f"💸 Баланс: {format_number(user['balance'])}"
            )
        elif pins >= 7:
            win_amount = int(bet * 2)
            user['balance'] += win_amount
            update_game_stats(user_id, True, bet, win_amount)
            text = (
                f"🎳 ** БОУЛИНГ ** 🎳\n\n"
                f"👍 Сбито {pins} кегль!\n\n"
                f"✅ ВЫИГРЫШ: x2\n"
                f"💰 +{format_number(win_amount)} кредиксов\n"
                f"💸 Баланс: {format_number(user['balance'])}"
            )
        elif pins >= 4:
            win_amount = int(bet * 1.5)
            user['balance'] += win_amount
            update_game_stats(user_id, True, bet, win_amount)
            text = (
                f"🎳 ** БОУЛИНГ ** 🎳\n\n"
                f"👌 Сбито {pins} кегль!\n\n"
                f"✅ ВЫИГРЫШ: x1.5\n"
                f"💰 +{format_number(win_amount)} кредиксов\n"
                f"💸 Баланс: {format_number(user['balance'])}"
            )
        else:
            update_game_stats(user_id, False, bet)
            text = (
                f"🎳 ** БОУЛИНГ ** 🎳\n\n"
                f"😢 Сбито всего {pins} кегль...\n\n"
                f"❌ ПРОИГРЫШ\n"
                f"💰 -{format_number(bet)} кредиксов\n"
                f"💸 Баланс: {format_number(user['balance'])}"
            )
        
        save_data()
    
    bot.send_message(message.chat.id, text)

# ====================== ИГРА МИНЫ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('мины') and not message.text.startswith('/'))
def mines_game(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: мины [ставка]")
        return
    
    bet = parse_bet(args[1])
    if bet is None:
        bot.send_message(message.chat.id, "❌ Неверный формат ставки.")
        return
    
    check, msg = check_bet(user_id, bet)
    if not check:
        bot.send_message(message.chat.id, msg)
        return
    
    user = get_user(user_id)
    
    if user.get('game') is not None:
        bot.send_message(message.chat.id, "❌ У тебя уже есть активная игра!")
        return
    
    with get_user_lock(user_id):
        # Списываем ставку
        user['balance'] -= bet
        
        # Создаем поле с минами
        num_mines = random.randint(1, 5)
        field = ['💎'] * (25 - num_mines) + ['💣'] * num_mines
        random.shuffle(field)
        
        user['game'] = {
            'type': 'mines',
            'bet': bet,
            'stage': 'playing',
            'field': field,
            'opened': [False] * 25,
            'mines': num_mines,
            'steps': 0
        }
        save_data()
    
    markup = types.InlineKeyboardMarkup(row_width=5)
    buttons = []
    for i in range(25):
        buttons.append(types.InlineKeyboardButton("⬜", callback_data=f"mines_{i}"))
    markup.add(*buttons)
    markup.add(types.InlineKeyboardButton("💰 Забрать", callback_data="mines_take"))
    
    bot.send_message(
        message.chat.id,
        f"💣 ** МИНЫ ** 💣\n\n"
        f"Ставка: {format_number(bet)}\n"
        f"Мин на поле: {num_mines}\n\n"
        f"Открывай ячейки, но берегись мин!\n"
        f"При проигрыше ставка сгорает!",
        reply_markup=markup
    )

# ====================== КРЕСТИКИ-НОЛИКИ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('крестики') and not message.text.startswith('/'))
def tictactoe_start(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 3:
        bot.send_message(message.chat.id, "❌ Использование: крестики [@ник] [ставка]")
        return
    
    target_username = args[1].replace('@', '').lower()
    bet = parse_bet(args[2])
    
    if bet is None:
        bot.send_message(message.chat.id, "❌ Неверный формат ставки.")
        return
    
    with data_lock:
        target_id = username_cache.get(target_username)
        if not target_id:
            bot.send_message(message.chat.id, "❌ Пользователь не найден!")
            return
        
        if target_id == user_id:
            bot.send_message(message.chat.id, "❌ Нельзя играть с самим собой!")
            return
        
        target_user = get_user(target_id)
        user = get_user(user_id)
        
        if user['balance'] < bet:
            bot.send_message(message.chat.id, f"❌ У тебя недостаточно средств! Нужно: {format_number(bet)}")
            return
        
        if target_user['balance'] < bet:
            bot.send_message(message.chat.id, "❌ У соперника недостаточно средств!")
            return
        
        if target_user.get('game') is not None or user.get('game') is not None:
            bot.send_message(message.chat.id, "❌ Один из игроков уже в игре!")
            return
        
        # Создаем игру
        game_id = f"ttt_{int(time.time())}_{random.randint(1000, 9999)}"
        tictactoe_games[game_id] = {
            'player1': user_id,
            'player2': target_id,
            'bet': bet,
            'board': ['⬜'] * 9,
            'turn': target_id,  # Первый ход у приглашенного
            'status': 'waiting'
        }
        
        # Блокируем игроков
        with get_user_lock(user_id), get_user_lock(target_id):
            user['game'] = {'type': 'tictactoe', 'game_id': game_id}
            target_user['game'] = {'type': 'tictactoe', 'game_id': game_id}
            
            # Списываем ставки
            user['balance'] -= bet
            target_user['balance'] -= bet
            
            save_data()
    
    markup = types.InlineKeyboardMarkup(row_width=3)
    buttons = []
    for i in range(9):
        buttons.append(types.InlineKeyboardButton("⬜", callback_data=f"ttt_{game_id}_{i}"))
    markup.add(*buttons)
    
    try:
        bot.send_message(
            int(target_id),
            f"⭕ ** КРЕСТИКИ-НОЛИКИ ** ❌\n\n"
            f"👤 Игрок @{message.from_user.username or 'Игрок'} приглашает тебя сыграть!\n"
            f"💰 Ставка: {format_number(bet)} кредиксов\n\n"
            f"Твой ход первый!",
            reply_markup=markup
        )
    except:
        pass
    
    bot.send_message(
        message.chat.id,
        f"⭕ ** КРЕСТИКИ-НОЛИКИ ** ❌\n\n"
        f"👤 Игрок: @{target_username}\n"
        f"💰 Ставка: {format_number(bet)} кредиксов\n\n"
        f"Ожидаем хода соперника..."
    )

# ====================== СИСТЕМА АЛМАЗОВ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'алмазы' and not message.text.startswith('/'))
def almazy_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    almazy_count = user.get('almazy', 0)
    
    text = (
        f"💎 ** АЛМАЗЫ ** 💎\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"У тебя: {almazy_count} алмазов\n\n"
        f"📊 Курс обмена:\n"
        f"  • 1 алмаз = {format_number(ALMAZY_RATES['common'])} кредиксов\n"
        f"  • 10 алмазов = {format_number(ALMAZY_RATES['rare'])} кредиксов\n"
        f"  • 50 алмазов = {format_number(ALMAZY_RATES['epic'])} кредиксов\n"
        f"  • 200 алмазов = {format_number(ALMAZY_RATES['legendary'])} кредиксов\n\n"
        f"📋 Команды:\n"
        f"  /обменять [количество] - обменять алмазы\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 💎"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['обменять'])
def exchange_almazy(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /обменять [количество]")
        return
    
    try:
        amount = int(args[1])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Количество должно быть положительным!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите число!")
        return
    
    user = get_user(user_id)
    
    if user.get('almazy', 0) < amount:
        bot.send_message(message.chat.id, f"❌ У тебя только {user.get('almazy', 0)} алмазов!")
        return
    
    # Определяем курс
    if amount >= 200:
        rate = ALMAZY_RATES['legendary'] // 200
    elif amount >= 50:
        rate = ALMAZY_RATES['epic'] // 50
    elif amount >= 10:
        rate = ALMAZY_RATES['rare'] // 10
    else:
        rate = ALMAZY_RATES['common']
    
    total = amount * rate
    
    with get_user_lock(user_id):
        user['almazy'] -= amount
        user['balance'] += total
        save_data()
    
    text = (
        f"✅ ** ОБМЕН АЛМАЗОВ ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💎 Обменяно: {amount} алмазов\n"
        f"💰 Получено: {format_number(total)} кредиксов\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💎 Осталось алмазов: {user['almazy']}\n"
        f"💰 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 💎"
    )
    bot.send_message(message.chat.id, text)

# ====================== СИСТЕМА ЧЕКОВ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('чек') and not message.text.startswith('/'))
def create_check(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: чек [сумма]")
        return
    
    try:
        amount = int(args[1])
        if amount < 1000:
            bot.send_message(message.chat.id, "❌ Минимальная сумма чека: 1000 кредиксов!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите число!")
        return
    
    user = get_user(user_id)
    
    if user['balance'] < amount:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств! Нужно: {format_number(amount)}")
        return
    
    # Генерируем код чека
    check_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    with data_lock, get_user_lock(user_id):
        user['balance'] -= amount
        checks[check_code] = {
            'creator': user_id,
            'amount': amount,
            'created': time.time(),
            'activated': False,
            'activator': None
        }
        save_data()
    
    text = (
        f"✅ ** ЧЕК СОЗДАН! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Сумма: {format_number(amount)} кредиксов\n"
        f"🔑 Код чека: {check_code}\n\n"
        f"📋 Отправь код друзьям:\n"
        f"  чековая {check_code}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💸 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y ✅"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('чековая') and not message.text.startswith('/'))
def activate_check(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.lower().split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: чековая [код]")
        return
    
    check_code = args[1].upper()
    
    with data_lock:
        if check_code not in checks:
            bot.send_message(message.chat.id, "❌ Чек не найден!")
            return
        
        check = checks[check_code]
        
        if check['activated']:
            bot.send_message(message.chat.id, "❌ Чек уже активирован!")
            return
        
        if check['creator'] == user_id:
            bot.send_message(message.chat.id, "❌ Нельзя активировать свой чек!")
            return
        
        user = get_user(user_id)
        
        with get_user_lock(user_id):
            user['balance'] += check['amount']
            check['activated'] = True
            check['activator'] = user_id
            check['activate_time'] = time.time()
            save_data()
    
    text = (
        f"✅ ** ЧЕК АКТИВИРОВАН! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Ты получил: +{format_number(check['amount'])} кредиксов\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💸 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y ✅"
    )
    bot.send_message(message.chat.id, text)
    
    try:
        bot.send_message(
            int(check['creator']),
            f"📢 ** ЧЕК АКТИВИРОВАН! **\n\n"
            f"Код {check_code} активирован пользователем @{message.from_user.username or 'Игрок'}\n"
            f"💰 Сумма: {format_number(check['amount'])}"
        )
    except:
        pass

# ====================== ЕЖЕДНЕВНЫЙ БОНУС ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'ежедневно' and not message.text.startswith('/'))
def daily_bonus(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    now = time.time()
    last_daily = user.get('last_daily', 0)
    
    if now - last_daily < 86400:
        remaining = 86400 - (now - last_daily)
        bot.send_message(
            message.chat.id,
            f"❌ Следующий бонус будет доступен через {format_time(remaining)}"
        )
        return
    
    streak = user.get('daily_streak', 0) + 1
    bonus = 15000 + (streak * 1000)
    
    with get_user_lock(user_id):
        user['balance'] += bonus
        user['last_daily'] = now
        user['daily_streak'] = streak
        save_data()
    
    text = (
        f"🎁 ** ЕЖЕДНЕВНЫЙ БОНУС ** 🎁\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔥 Стрик: {streak} дней\n"
        f"💰 Ты получил: +{format_number(bonus)} кредиксов\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💸 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 🎁"
    )
    bot.send_message(message.chat.id, text)

# ====================== ЛОТЕРЕЯ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'лотерея' and not message.text.startswith('/'))
def lottery_info(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    now = time.time()
    if now > lottery['end_time']:
        # Розыгрыш
        if lottery['tickets']:
            winner_id = random.choice(list(lottery['tickets'].keys()))
            winner = get_user(winner_id)
            
            with data_lock:
                winner['balance'] += lottery['pot']
                lottery['last_win'] = {
                    'user_id': winner_id,
                    'amount': lottery['pot'],
                    'time': now
                }
                lottery['pot'] = 0
                lottery['tickets'] = {}
                lottery['end_time'] = now + 86400
                save_data()
            
            try:
                bot.send_message(
                    int(winner_id),
                    f"🎰 ** ЛОТЕРЕЯ! ** 🎰\n\n"
                    f"🎉 Ты выиграл лотерею!\n"
                    f"💰 Сумма: +{format_number(lottery['pot'])} кредиксов"
                )
            except:
                pass
    
    now = time.time()
    text = (
        f"🎰 ** ЛОТЕРЕЯ ** 🎰\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Призовой фонд: {format_number(lottery['pot'])} кредиксов\n"
        f"🎫 Билетов продано: {len(lottery['tickets'])}\n"
        f"⏱ До розыгрыша: {format_time(int(lottery['end_time'] - now))}\n\n"
        f"📋 Цена билета: 1000 кредиксов\n"
        f"  /купитьбилет [количество] - купить билеты\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 🎰"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['купитьбилет'])
def buy_lottery_ticket(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /купитьбилет [количество]")
        return
    
    try:
        amount = int(args[1])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Количество должно быть положительным!")
            return
        if amount > 100:
            bot.send_message(message.chat.id, "❌ Максимум 100 билетов за раз!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите число!")
        return
    
    user = get_user(user_id)
    total_cost = amount * 1000
    
    if user['balance'] < total_cost:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств! Нужно: {format_number(total_cost)}")
        return
    
    with data_lock, get_user_lock(user_id):
        user['balance'] -= total_cost
        lottery['pot'] += total_cost
        if user_id not in lottery['tickets']:
            lottery['tickets'][user_id] = 0
        lottery['tickets'][user_id] += amount
        save_data()
    
    text = (
        f"✅ ** БИЛЕТЫ КУПЛЕНЫ! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🎫 Куплено билетов: {amount}\n"
        f"💰 Потрачено: {format_number(total_cost)}\n"
        f"🎰 Призовой фонд: {format_number(lottery['pot'])}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💸 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 🎰"
    )
    bot.send_message(message.chat.id, text)

# ====================== СИСТЕМА БАНКА ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'банк' and not message.text.startswith('/'))
def bank_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    
    text = (
        f"🏦 ** БАНК ** 🏦\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Твой баланс: {format_number(user['balance'])}\n"
        f"💎 KRDS: {user['krds_balance']}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📋 ** Доступные операции: **\n\n"
        f"💳 ** Кредиты **\n"
        f"  • Максимум: 150,000 кредиксов\n"
        f"  • Возврат: x1.4 (140%)\n"
        f"  • Одновременно только 1 кредит\n\n"
    )
    
    if user.get('bank_loan'):
        loan = user['bank_loan']
        total_to_pay = int(loan['amount'] * 1.4)
        remaining = total_to_pay - loan.get('paid', 0)
        text += (
            f"💳 ** Твой кредит: **\n"
            f"  • Сумма: {format_number(loan['amount'])}\n"
            f"  • Нужно вернуть: {format_number(total_to_pay)}\n"
            f"  • Осталось: {format_number(remaining)}\n\n"
            f"  💰 погасить [сумма] - погасить кредит\n\n"
        )
    else:
        text += "  ✅ У тебя нет активных кредитов\n"
        text += "  💰 кредит [сумма] - взять кредит\n\n"
    
    text += (
        f"💰 ** Депозиты **\n"
        f"  • Процент: 5% в час\n"
        f"  • Минимум: 10,000 кредиксов\n\n"
    )
    
    if user.get('bank_deposit', 0) > 0:
        deposit = user['bank_deposit']
        deposit_time = user.get('deposit_time', time.time())
        hours_passed = (time.time() - deposit_time) / 3600
        profit = int(deposit * 0.05 * hours_passed)
        text += (
            f"💰 ** Твой депозит: **\n"
            f"  • Сумма: {format_number(deposit)}\n"
            f"  • Накоплено: +{format_number(profit)}\n"
            f"  • забратьдепозит - забрать с процентами\n\n"
        )
    else:
        text += "  💰 депозит [сумма] - открыть депозит\n\n"
    
    text += "━━━━━━━━━━━━━━━━━━━━━━\nru k.y 🏦"
    
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('кредит') and not message.text.startswith('/'))
def loan_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: кредит [сумма]\nМаксимум: 150000")
        return
    
    try:
        amount = int(args[1])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной!")
            return
        if amount > 150000:
            bot.send_message(message.chat.id, "❌ Максимальная сумма кредита: 150000!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите число!")
        return
    
    user = get_user(user_id)
    
    if user.get('bank_loan'):
        bot.send_message(message.chat.id, "❌ У тебя уже есть активный кредит! Сначала погаси его.")
        return
    
    with get_user_lock(user_id):
        user['bank_loan'] = {
            'amount': amount,
            'paid': 0,
            'time': time.time()
        }
        user['balance'] += amount
        save_data()
    
    text = (
        f"✅ ** КРЕДИТ ПОЛУЧЕН! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Сумма: +{format_number(amount)} кредиксов\n"
        f"💳 Вернуть нужно: {format_number(int(amount * 1.4))}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💸 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 💳"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('погасить') and not message.text.startswith('/'))
def repay_loan_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: погасить [сумма]")
        return
    
    try:
        amount = int(args[1])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите число!")
        return
    
    user = get_user(user_id)
    
    if not user.get('bank_loan'):
        bot.send_message(message.chat.id, "❌ У тебя нет активного кредита!")
        return
    
    loan = user['bank_loan']
    total_to_pay = int(loan['amount'] * 1.4)
    remaining = total_to_pay - loan.get('paid', 0)
    
    if amount > remaining:
        bot.send_message(message.chat.id, f"❌ Тебе осталось погасить только {format_number(remaining)}!")
        return
    
    if user['balance'] < amount:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств! Нужно: {format_number(amount)}")
        return
    
    with get_user_lock(user_id):
        user['balance'] -= amount
        loan['paid'] = loan.get('paid', 0) + amount
        
        if loan['paid'] >= total_to_pay:
            user['bank_loan'] = None
            text = (
                f"✅ ** КРЕДИТ ПОЛНОСТЬЮ ПОГАШЕН! ** ✅\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"💰 Погашено: {format_number(amount)}\n"
                f"💳 Кредит закрыт!\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"💸 Новый баланс: {format_number(user['balance'])}\n"
                f"ru k.y ✅"
            )
        else:
            text = (
                f"✅ ** ПЛАТЕЖ ПРИНЯТ! ** ✅\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"💰 Погашено: {format_number(amount)}\n"
                f"💳 Осталось: {format_number(remaining - amount)}\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"💸 Новый баланс: {format_number(user['balance'])}\n"
                f"ru k.y ✅"
            )
        
        save_data()
    
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('депозит') and not message.text.startswith('/'))
def deposit_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: депозит [сумма]\nМинимум: 10000")
        return
    
    try:
        amount = int(args[1])
        if amount < 10000:
            bot.send_message(message.chat.id, "❌ Минимальная сумма депозита: 10000!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите число!")
        return
    
    user = get_user(user_id)
    
    if user.get('bank_deposit', 0) > 0:
        bot.send_message(message.chat.id, "❌ У тебя уже есть активный депозит!")
        return
    
    if user['balance'] < amount:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств! Нужно: {format_number(amount)}")
        return
    
    with get_user_lock(user_id):
        user['balance'] -= amount
        user['bank_deposit'] = amount
        user['deposit_time'] = time.time()
        save_data()
    
    text = (
        f"✅ ** ДЕПОЗИТ ОТКРЫТ! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Сумма: {format_number(amount)} кредиксов\n"
        f"📈 Процент: 5% в час\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💸 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 💰"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'забратьдепозит' and not message.text.startswith('/'))
def withdraw_deposit_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    
    if user.get('bank_deposit', 0) <= 0:
        bot.send_message(message.chat.id, "❌ У тебя нет активного депозита!")
        return
    
    deposit = user['bank_deposit']
    deposit_time = user.get('deposit_time', time.time())
    hours_passed = (time.time() - deposit_time) / 3600
    profit = int(deposit * 0.05 * hours_passed)
    total = deposit + profit
    
    with get_user_lock(user_id):
        user['balance'] += total
        user['bank_deposit'] = 0
        user['deposit_time'] = 0
        save_data()
    
    text = (
        f"✅ ** ДЕПОЗИТ ЗАКРЫТ! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Сумма депозита: {format_number(deposit)}\n"
        f"📈 Проценты: +{format_number(profit)}\n"
        f"💸 Итого: +{format_number(total)}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 💰"
    )
    bot.send_message(message.chat.id, text)

# ====================== ТЕЛЕФОН И МИКРОЗАЙМЫ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'телефон' and not message.text.startswith('/'))
def phone_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    text = (
        f"📱 ** ТЕЛЕФОН ** 📱\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📞 Доступные функции:\n\n"
        f"💰 ** Микрозаймы **\n"
        f"  • Сумма: до 10,000 кредиксов\n"
        f"  • Срок: 1 час\n"
        f"  • Возврат: x1.2 (120%)\n"
        f"  • Команда: микрозайм [сумма]\n\n"
        f"📱 ** Контакты **\n"
        f"  • Поддержка: {OWNER_USERNAME}\n"
        f"  • Канал: {CHANNEL_USERNAME}\n"
        f"  • Чат: {CHAT_LINK}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 📱"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('микрозайм') and not message.text.startswith('/'))
def microloan_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: микрозайм [сумма]\nМаксимум: 10000")
        return
    
    try:
        amount = int(args[1])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной!")
            return
        if amount > 10000:
            bot.send_message(message.chat.id, "❌ Максимальная сумма микрозайма: 10000!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите число!")
        return
    
    user = get_user(user_id)
    
    if user.get('bank_loan') and user['bank_loan'].get('type') == 'micro':
        loan_time = user['bank_loan'].get('time', 0)
        if time.time() - loan_time < 3600:
            remaining = int((loan_time + 3600 - time.time()) / 60)
            bot.send_message(message.chat.id, f"❌ У тебя уже есть активный микрозайм! Подожди еще {remaining} мин.")
            return
    
    with get_user_lock(user_id):
        user['balance'] += amount
        user['bank_loan'] = {
            'type': 'micro',
            'amount': amount,
            'paid': 0,
            'time': time.time()
        }
        save_data()
    
    text = (
        f"📱 ** МИКРОЗАЙМ ПОЛУЧЕН! ** 📱\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Сумма: +{format_number(amount)} кредиксов\n"
        f"⏱ Срок: 1 час\n"
        f"💳 Вернуть нужно: {format_number(int(amount * 1.2))}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💸 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 📱"
    )
    bot.send_message(message.chat.id, text)

# ====================== ПИТОМЦЫ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'питомцы' and not message.text.startswith('/'))
def pets_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    pets = user.get('pets', {})
    
    text = "🐾 ** ПИТОМЦЫ ** 🐾\n\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    if pets:
        now = time.time()
        for pet_id, pet_data in pets.items():
            if pet_id in PETS_DATA:
                data = PETS_DATA[pet_id]
                last_feed = user.get('pet_last_feed', {}).get(pet_id, now)
                hours_since_feed = (now - last_feed) / 3600
                
                hunger = max(0, 100 - int(hours_since_feed * 20))
                happiness = max(0, 100 - int(hours_since_feed * 10))
                
                if hunger < 30:
                    status = "😫 Голодный"
                elif hunger < 70:
                    status = "😐 Нормально"
                else:
                    status = "😊 Сытый"
                
                text += (
                    f"{data['icon']} {data['name']}\n"
                    f"  • Редкость: {data['rarity']}\n"
                    f"  • 🍖 Сытость: {hunger}% ({status})\n"
                    f"  • 😊 Счастье: {happiness}%\n"
                    f"  • 💵 Доход: +{data['income']}/час\n"
                    f"  • 📝 {data['signature']}\n\n"
                )
        
        text += f"🍖 Корм: {user.get('pet_food', 0)} шт.\n"
        text += f"  покормить [id] - покормить\n"
    else:
        text += "У тебя пока нет питомцев!\n"
        text += "Купи в магазине: магазинпитомцев\n\n"
    
    text += "━━━━━━━━━━━━━━━━━━━━━━\nru k.y 🐾"
    
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'магазинпитомцев' and not message.text.startswith('/'))
def pet_shop_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    
    text = "🛒 ** МАГАЗИН ПИТОМЦЕВ ** 🛒\n\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for pet_id, data in PETS_DATA.items():
        text += (
            f"{data['icon']} {data['name']}\n"
            f"  • 💰 Цена: {format_number(data['price'])}\n"
            f"  • ✨ Редкость: {data['rarity']}\n"
            f"  • 💵 Доход: +{data['income']}/час\n"
            f"  • 📝 {data['description']}\n"
            f"  • Подпись: {data['signature']}\n"
            f"  • купитьпитомца {pet_id}\n\n"
        )
    
    text += "━━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"💰 Твой баланс: {format_number(user['balance'])}\n"
    text += f"🍖 Корм: {user.get('pet_food', 0)} шт.\n"
    text += "━━━━━━━━━━━━━━━━━━━━━━\nru k.y 🛒"
    
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('купитьпитомца') and not message.text.startswith('/'))
def buy_pet_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: купитьпитомца [id питомца]")
        return
    
    pet_id = args[1]
    if pet_id not in PETS_DATA:
        bot.send_message(message.chat.id, "❌ Питомец не найден!")
        return
    
    user = get_user(user_id)
    pet = PETS_DATA[pet_id]
    
    if user['balance'] < pet['price']:
        bot.send_message(message.chat.id, 
            f"❌ Недостаточно средств! Нужно: {format_number(pet['price'])}")
        return
    
    with get_user_lock(user_id):
        user['balance'] -= pet['price']
        if 'pets' not in user:
            user['pets'] = {}
        user['pets'][pet_id] = {
            'bought': time.time(),
            'level': 1
        }
        if 'pet_last_feed' not in user:
            user['pet_last_feed'] = {}
        user['pet_last_feed'][pet_id] = time.time()
        save_data()
    
    text = (
        f"✅ ** ПИТОМЕЦ КУПЛЕН! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{pet['icon']} Ты купил: {pet['name']}\n"
        f"💰 Цена: {format_number(pet['price'])}\n"
        f"💵 Доход: +{pet['income']}/час\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 🐾"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('покормить') and not message.text.startswith('/'))
def feed_pet_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: покормить [id питомца]")
        return
    
    pet_id = args[1]
    user = get_user(user_id)
    
    if pet_id not in user.get('pets', {}):
        bot.send_message(message.chat.id, "❌ У тебя нет такого питомца!")
        return
    
    if user.get('pet_food', 0) <= 0:
        bot.send_message(message.chat.id, "❌ У тебя нет корма!")
        return
    
    with get_user_lock(user_id):
        user['pet_food'] -= 1
        user['pet_last_feed'][pet_id] = time.time()
        save_data()
    
    pet = PETS_DATA[pet_id]
    
    text = (
        f"🍖 ** ПИТОМЕЦ ПОКОРМЛЕН! ** 🍖\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{pet['icon']} {pet['name']} сыт и счастлив!\n"
        f"🍖 Осталось корма: {user['pet_food']} шт.\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"ru k.y 🍖"
    )
    bot.send_message(message.chat.id, text)

# ====================== БИЗНЕС ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'бизнес' and not message.text.startswith('/'))
def business_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    businesses = user.get('businesses', {})
    
    text = "💼 ** БИЗНЕС ** 💼\n\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    if businesses:
        now = time.time()
        total_income = 0
        
        for biz_id, biz_data in businesses.items():
            if biz_id in BUSINESS_DATA:
                data = BUSINESS_DATA[biz_id]
                level = biz_data.get('level', 1)
                income = data['base_income'] * (data['upgrade_mult'] ** (level - 1))
                
                last_collect = user.get('business_last_collect', {}).get(biz_id, now)
                time_passed = now - last_collect
                hours_passed = time_passed / 3600
                pending = int(income * hours_passed)
                total_income += pending
                
                text += (
                    f"{data['icon']} {data['name']} (ур. {level})\n"
                    f"  • 💵 Доход: +{format_number(income)}/час\n"
                    f"  • ⏳ Накоплено: +{format_number(pending)}\n"
                    f"  • улучшитьбизнес {biz_id} - улучшить\n\n"
                )
        
        text += f"💸 Всего накоплено: +{format_number(total_income)}\n"
        text += "💰 собратьбизнес - собрать доход\n\n"
    else:
        text += "У тебя пока нет бизнеса!\n"
        text += "Купи в магазине: магазинбизнеса\n\n"
    
    text += "━━━━━━━━━━━━━━━━━━━━━━\nru k.y 💼"
    
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'магазинбизнеса' and not message.text.startswith('/'))
def business_shop_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    
    text = "🏪 ** МАГАЗИН БИЗНЕСА ** 🏪\n\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for biz_id, data in BUSINESS_DATA.items():
        text += (
            f"{data['icon']} {data['name']}\n"
            f"  • 💰 Цена: {format_number(data['price'])}\n"
            f"  • 💵 Доход: +{data['base_income']}/час\n"
            f"  • 📝 {data['description']}\n"
            f"  • Подпись: {data['signature']}\n"
            f"  • купитьбизнес {biz_id}\n\n"
        )
    
    text += "━━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"💰 Твой баланс: {format_number(user['balance'])}\n"
    text += "━━━━━━━━━━━━━━━━━━━━━━\nru k.y 🏪"
    
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('купитьбизнес') and not message.text.startswith('/'))
def buy_business_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: купитьбизнес [id бизнеса]")
        return
    
    biz_id = args[1]
    if biz_id not in BUSINESS_DATA:
        bot.send_message(message.chat.id, "❌ Бизнес не найден!")
        return
    
    user = get_user(user_id)
    biz = BUSINESS_DATA[biz_id]
    
    if user['balance'] < biz['price']:
        bot.send_message(message.chat.id, 
            f"❌ Недостаточно средств! Нужно: {format_number(biz['price'])}")
        return
    
    if biz_id in user.get('businesses', {}):
        bot.send_message(message.chat.id, "❌ У тебя уже есть такой бизнес!")
        return
    
    with get_user_lock(user_id):
        user['balance'] -= biz['price']
        if 'businesses' not in user:
            user['businesses'] = {}
        user['businesses'][biz_id] = {
            'level': 1,
            'bought': time.time()
        }
        if 'business_last_collect' not in user:
            user['business_last_collect'] = {}
        user['business_last_collect'][biz_id] = time.time()
        save_data()
    
    text = (
        f"✅ ** БИЗНЕС КУПЛЕН! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{biz['icon']} Ты купил: {biz['name']}\n"
        f"💰 Цена: {format_number(biz['price'])}\n"
        f"💵 Доход: +{biz['base_income']}/час\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 💼"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('улучшитьбизнес') and not message.text.startswith('/'))
def upgrade_business_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: улучшитьбизнес [id бизнеса]")
        return
    
    biz_id = args[1]
    user = get_user(user_id)
    
    if biz_id not in user.get('businesses', {}):
        bot.send_message(message.chat.id, "❌ У тебя нет такого бизнеса!")
        return
    
    if biz_id not in BUSINESS_DATA:
        bot.send_message(message.chat.id, "❌ Бизнес не найден!")
        return
    
    biz = BUSINESS_DATA[biz_id]
    user_biz = user['businesses'][biz_id]
    current_level = user_biz.get('level', 1)
    
    if current_level >= biz['max_level']:
        bot.send_message(message.chat.id, "❌ Бизнес уже максимального уровня!")
        return
    
    upgrade_cost = biz['upgrade_cost'] * current_level
    
    if user['balance'] < upgrade_cost:
        bot.send_message(message.chat.id, 
            f"❌ Недостаточно средств! Нужно: {format_number(upgrade_cost)}")
        return
    
    with get_user_lock(user_id):
        user['balance'] -= upgrade_cost
        user['businesses'][biz_id]['level'] = current_level + 1
        save_data()
    
    new_income = biz['base_income'] * (biz['upgrade_mult'] ** current_level)
    
    text = (
        f"✅ ** БИЗНЕС УЛУЧШЕН! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{biz['icon']} {biz['name']}\n"
        f"📈 Уровень: {current_level} → {current_level + 1}\n"
        f"💰 Стоимость: {format_number(upgrade_cost)}\n"
        f"💵 Новый доход: +{format_number(new_income)}/час\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 📈"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'собратьбизнес' and not message.text.startswith('/'))
def collect_business_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    businesses = user.get('businesses', {})
    
    if not businesses:
        bot.send_message(message.chat.id, "❌ У тебя нет бизнеса!")
        return
    
    now = time.time()
    total_collected = 0
    collected_text = []
    
    with get_user_lock(user_id):
        for biz_id, biz_data in businesses.items():
            if biz_id in BUSINESS_DATA:
                data = BUSINESS_DATA[biz_id]
                level = biz_data.get('level', 1)
                income = data['base_income'] * (data['upgrade_mult'] ** (level - 1))
                
                last_collect = user.get('business_last_collect', {}).get(biz_id, now)
                time_passed = now - last_collect
                hours_passed = time_passed / 3600
                earned = int(income * hours_passed)
                
                if earned > 0:
                    total_collected += earned
                    if 'business_last_collect' not in user:
                        user['business_last_collect'] = {}
                    user['business_last_collect'][biz_id] = now
                    collected_text.append(f"{data['icon']} {data['name']}: +{format_number(earned)}")
        
        if total_collected > 0:
            user['balance'] += total_collected
            save_data()
    
    if total_collected > 0:
        text = (
            f"✅ ** СБОР С БИЗНЕСА ** ✅\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{chr(10).join(collected_text)}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 Всего собрано: +{format_number(total_collected)} кредиксов\n"
            f"💸 Новый баланс: {format_number(user['balance'])}\n"
            f"ru k.y 💼"
        )
        bot.send_message(message.chat.id, text)
    else:
        bot.send_message(message.chat.id, "⏳ Доход ещё не накопился! Приходи через час.")

# ====================== КЛАНЫ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'клан' and not message.text.startswith('/'))
def clan_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    clan_id = user.get('clan')
    
    if clan_id and clan_id in clans:
        clan = clans[clan_id]
        text = (
            f"🏰 ** КЛАН {clan['name']} ** 🏰\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"👑 Владелец: {clan['owner']}\n"
            f"👥 Участников: {len(clan['members'])}/{clan['max_members']}\n"
            f"💰 Казна: {format_number(clan.get('balance', 0))}\n"
            f"📊 Опыт: {clan.get('exp', 0)}\n"
            f"📅 Создан: {datetime.fromtimestamp(clan['created']).strftime('%d.%m.%Y')}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📋 Команды:\n"
            f"  клан инфо - информация\n"
            f"  клан топ - топ кланов\n"
            f"  клан пополнить [сумма] - пополнить казну\n"
            f"  клан выйти - выйти из клана\n"
        )
    else:
        text = (
            f"🏰 ** КЛАНЫ ** 🏰\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"Ты не состоишь в клане!\n\n"
            f"📋 Команды:\n"
            f"  создатьклан [название] - создать клан\n"
            f"  кланы - список кланов\n"
        )
    
    text += "\n━━━━━━━━━━━━━━━━━━━━━━\nru k.y 🏰"
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('создатьклан') and not message.text.startswith('/'))
def create_clan_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) < 2:
        bot.send_message(message.chat.id, "❌ Использование: создатьклан [название]")
        return
    
    clan_name = ' '.join(args[1:])
    
    user = get_user(user_id)
    
    if user.get('clan'):
        bot.send_message(message.chat.id, "❌ Ты уже состоишь в клане!")
        return
    
    if user['balance'] < 100000:
        bot.send_message(message.chat.id, "❌ Для создания клана нужно 100,000 кредиксов!")
        return
    
    clan_id = f"clan_{int(time.time())}_{random.randint(1000, 9999)}"
    
    with data_lock, get_user_lock(user_id):
        clans[clan_id] = {
            'name': clan_name,
            'owner': user_id,
            'members': [user_id],
            'max_members': 10,
            'balance': 0,
            'exp': 0,
            'created': time.time()
        }
        user['clan'] = clan_id
        user['balance'] -= 100000
        save_data()
    
    text = (
        f"✅ ** КЛАН СОЗДАН! ** ✅\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🏰 Название: {clan_name}\n"
        f"👑 Ты стал владельцем!\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Новый баланс: {format_number(user['balance'])}\n"
        f"ru k.y 🏰"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'кланы' and not message.text.startswith('/'))
def clans_list(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    if not clans:
        bot.send_message(message.chat.id, "📊 Пока нет созданных кланов.")
        return
    
    sorted_clans = sorted(clans.items(), key=lambda x: x[1].get('exp', 0), reverse=True)[:10]
    
    text = "🏆 ** ТОП 10 КЛАНОВ ** 🏆\n\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for i, (clan_id, clan) in enumerate(sorted_clans, 1):
        text += f"{i}. 🏰 {clan['name']}\n"
        text += f"   👥 Участников: {len(clan['members'])}\n"
        text += f"   📊 Опыт: {clan.get('exp', 0)}\n\n"
    
    text += "━━━━━━━━━━━━━━━━━━━━━━\nru k.y 🏆"
    
    bot.send_message(message.chat.id, text)

# ====================== КЕЙСЫ ======================
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'кейсы' and not message.text.startswith('/'))
def cases_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    
    text = "📦 ** КЕЙСЫ ** 📦\n\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for case_id, case in CASES.items():
        text += (
            f"{case['icon']} {case['name']}\n"
            f"  • 💰 Цена: {format_number(case['price'])}\n"
            f"  • 💎 Выигрыш: {format_number(case['min_win'])} - {format_number(case['max_win'])}\n"
            f"  • открыть {case_id}\n\n"
        )
    
    text += f"━━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"💰 Твой баланс: {format_number(user['balance'])}\n"
    text += f"ru k.y 📦"
    
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: message.text and message.text.lower().startswith('открыть') and not message.text.startswith('/'))
def open_case_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены!")
        return
    
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: открыть [id кейса]")
        return
    
    case_id = args[1]
    if case_id not in CASES:
        bot.send_message(message.chat.id, "❌ Кейс не найден!")
        return
    
    user = get_user(user_id)
    case = CASES[case_id]
    
    # Проверка на ивентовый кейс
    if case_id == 'case6':
        last_open = user.get('last_case6_open', 0)
        if time.time() - last_open < 86400:
            remaining = 86400 - (time.time() - last_open)
            bot.send_message(message.chat.id, f"❌ Ивентовый кейс можно открыть раз в сутки! Осталось: {format_time(remaining)}")
            return
    
    if case['price'] > 0 and user['balance'] < case['price']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств! Нужно: {format_number(case['price'])}")
        return
    
    win = random.randint(case['min_win'], case['max_win'])
    
    # Добавляем очки эвента
    add_event_points(user_id, win // 1000)
    
    # Шанс на алмазы
    if random.random() < 0.1:  # 10% шанс
        almazy_win = random.randint(1, 5)
        with get_user_lock(user_id):
            if case['price'] > 0:
                user['balance'] -= case['price']
            user['balance'] += win
            user['almazy'] = user.get('almazy', 0) + almazy_win
            if case_id == 'case6':
                user['last_case6_open'] = time.time()
            save_data()
        
        text = (
            f"🎉 ** ОТКРЫТИЕ КЕЙСА! ** 🎉\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"📦 Кейс: {case['name']}\n"
            f"💰 Выигрыш: +{format_number(win)} кредиксов\n"
            f"💎 Алмазы: +{almazy_win} 💎\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💸 Новый баланс: {format_number(user['balance'])}\n"
            f"💎 Алмазов: {user.get('almazy', 0)}\n"
            f"ru k.y 🎉"
        )
    else:
        with get_user_lock(user_id):
            if case['price'] > 0:
                user['balance'] -= case['price']
            user['balance'] += win
            if case_id == 'case6':
                user['last_case6_open'] = time.time()
            save_data()
        
        text = (
            f"🎉 ** ОТКРЫТИЕ КЕЙСА! ** 🎉\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"📦 Кейс: {case['name']}\n"
            f"💰 Выигрыш: +{format_number(win)} кредиксов\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💸 Новый баланс: {format_number(user['balance'])}\n"
            f"ru k.y 🎉"
        )
    
    bot.send_message(message.chat.id, text)

# ====================== ОБРАБОТЧИК INLINE КНОПОК ======================
@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    user_id = str(call.from_user.id)
    if is_banned(user_id):
        bot.answer_callback_query(call.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    
    # ---------------------- ОРЁЛ/РЕШКА ----------------------
    if call.data.startswith('coin_'):
        parts = call.data.split('_')
        choice = parts[1]
        bet = int(parts[2])
        
        result = random.choice(['orel', 'reshka'])
        won = (choice == result)
        
        with get_user_lock(user_id):
            if won:
                win_amount = int(bet * 2)
                user['balance'] += win_amount
                update_game_stats(user_id, True, bet, win_amount)
                add_event_points(user_id, 10)  # Добавляем очки эвента
                text = (
                    f"🪙 ** ОРЁЛ/РЕШКА ** 🪙\n\n"
                    f"Ты выбрал: {'🦅 Орёл' if choice == 'orel' else '💀 Решка'}\n"
                    f"Результат: {'🦅 Орёл' if result == 'orel' else '💀 Решка'}\n\n"
                    f"✅ ТЫ ВЫИГРАЛ! +{format_number(win_amount)} кредиксов\n"
                    f"💰 Баланс: {format_number(user['balance'])}"
                )
            else:
                update_game_stats(user_id, False, bet)
                text = (
                    f"🪙 ** ОРЁЛ/РЕШКА ** 🪙\n\n"
                    f"Ты выбрал: {'🦅 Орёл' if choice == 'orel' else '💀 Решка'}\n"
                    f"Результат: {'🦅 Орёл' if result == 'orel' else '💀 Решка'}\n\n"
                    f"❌ ТЫ ПРОИГРАЛ! -{format_number(bet)} кредиксов\n"
                    f"💰 Баланс: {format_number(user['balance'])}"
                )
            
            user['game'] = None
            save_data()
        
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    # ---------------------- КВАК ----------------------
    elif call.data == 'quak_next':
        if user.get('game') is None or user['game'].get('type') != 'quak':
            bot.answer_callback_query(call.id, "❌ Игра не найдена!")
            return
        
        game = user['game']
        if game.get('stage') != 'playing':
            bot.answer_callback_query(call.id, "❌ Игра уже закончена!")
            return
        
        with get_user_lock(user_id):
            # Шанс проигрыша 20%
            if random.random() < 0.2:
                game['stage'] = 'lost'
                update_game_stats(user_id, False, game['bet'])
                text = (
                    f"🐸 ** КВАК ** 🐸\n\n"
                    f"💥 БАБАХ! Ты проиграл!\n\n"
                    f"❌ Проигрыш: -{format_number(game['bet'])} кредиксов\n"
                    f"💰 Баланс: {format_number(user['balance'])}"
                )
                user['game'] = None
                bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
            else:
                game['level'] += 1
                
                if game['level'] > 10:
                    win_amount = int(game['bet'] * QUAK_MULTIPLIERS[10])
                    user['balance'] += win_amount
                    update_game_stats(user_id, True, game['bet'], win_amount)
                    add_event_points(user_id, 50)  # Добавляем очки эвента
                    text = (
                        f"🐸 ** КВАК ** 🐸\n\n"
                        f"🎉 Ты прошёл все уровни!\n\n"
                        f"✅ Выигрыш: +{format_number(win_amount)} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
                    user['game'] = None
                    bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
                else:
                    current_mult = QUAK_MULTIPLIERS[game['level']]
                    potential_win = int(game['bet'] * current_mult)
                    
                    markup = types.InlineKeyboardMarkup()
                    markup.add(
                        types.InlineKeyboardButton("🐸 КВАК!", callback_data="quak_next"),
                        types.InlineKeyboardButton("💰 Забрать", callback_data="quak_take")
                    )
                    
                    bot.edit_message_text(
                        f"🐸 ** КВАК ** 🐸\n\n"
                        f"Уровень: {game['level']}/10\n"
                        f"Множитель: x{current_mult}\n"
                        f"Забрать сейчас: {format_number(potential_win)}\n\n"
                        f"Жми КВАК!",
                        call.message.chat.id,
                        call.message.message_id,
                        reply_markup=markup
                    )
            
            save_data()
        bot.answer_callback_query(call.id)
    
    elif call.data == 'quak_take':
        if user.get('game') is None or user['game'].get('type') != 'quak':
            bot.answer_callback_query(call.id, "❌ Игра не найдена!")
            return
        
        game = user['game']
        if game.get('stage') != 'playing':
            bot.answer_callback_query(call.id, "❌ Игра уже закончена!")
            return
        
        with get_user_lock(user_id):
            win_amount = int(game['bet'] * QUAK_MULTIPLIERS[game['level']])
            user['balance'] += win_amount
            update_game_stats(user_id, True, game['bet'], win_amount)
            add_event_points(user_id, 30)  # Добавляем очки эвента
            
            text = (
                f"🐸 ** КВАК ** 🐸\n\n"
                f"💰 Ты забрал x{QUAK_MULTIPLIERS[game['level']]}!\n\n"
                f"✅ Выигрыш: +{format_number(win_amount)} кредиксов\n"
                f"💰 Баланс: {format_number(user['balance'])}"
            )
            user['game'] = None
            save_data()
        
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    # ---------------------- КРЕСТИКИ-НОЛИКИ ----------------------
    elif call.data.startswith('ttt_'):
        parts = call.data.split('_')
        game_id = parts[1]
        pos = int(parts[2])
        
        if game_id not in tictactoe_games:
            bot.answer_callback_query(call.id, "❌ Игра не найдена!")
            return
        
        game = tictactoe_games[game_id]
        
        if game['turn'] != user_id:
            bot.answer_callback_query(call.id, "❌ Сейчас не твой ход!")
            return
        
        if game['board'][pos] != '⬜':
            bot.answer_callback_query(call.id, "❌ Клетка уже занята!")
            return
        
        # Определяем символ игрока
        symbol = '❌' if game['player1'] == user_id else '⭕'
        game['board'][pos] = symbol
        
        # Проверяем победу
        win_combinations = [
            [0,1,2], [3,4,5], [6,7,8],
            [0,3,6], [1,4,7], [2,5,8],
            [0,4,8], [2,4,6]
        ]
        
        winner = None
        for combo in win_combinations:
            if game['board'][combo[0]] == game['board'][combo[1]] == game['board'][combo[2]] != '⬜':
                winner = user_id
                break
        
        if winner:
            # Игрок выиграл
            with data_lock, get_user_lock(game['player1']), get_user_lock(game['player2']):
                player1 = get_user(game['player1'])
                player2 = get_user(game['player2'])
                
                if winner == game['player1']:
                    player1['balance'] += game['bet'] * 2
                    update_game_stats(game['player1'], True, game['bet'], game['bet'] * 2)
                    update_game_stats(game['player2'], False, game['bet'])
                    add_event_points(game['player1'], 100)  # Добавляем очки эвента
                    winner_name = "Игрок 1"
                else:
                    player2['balance'] += game['bet'] * 2
                    update_game_stats(game['player2'], True, game['bet'], game['bet'] * 2)
                    update_game_stats(game['player1'], False, game['bet'])
                    add_event_points(game['player2'], 100)  # Добавляем очки эвента
                    winner_name = "Игрок 2"
                
                # Очищаем игры у игроков
                player1['game'] = None
                player2['game'] = None
                
                del tictactoe_games[game_id]
                save_data()
            
            board_display = '\n'.join([''.join(game['board'][i:i+3]) for i in range(0, 9, 3)])
            
            text = (
                f"⭕ ** КРЕСТИКИ-НОЛИКИ ** ❌\n\n"
                f"{board_display}\n\n"
                f"🎉 ПОБЕДИЛ {winner_name}!\n"
                f"💰 Выигрыш: {format_number(game['bet'] * 2)} кредиксов"
            )
            
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
            bot.answer_callback_query(call.id)
            return
        
        # Проверка на ничью
        if '⬜' not in game['board']:
            with data_lock, get_user_lock(game['player1']), get_user_lock(game['player2']):
                player1 = get_user(game['player1'])
                player2 = get_user(game['player2'])
                
                # Возврат ставок
                player1['balance'] += game['bet']
                player2['balance'] += game['bet']
                update_game_stats(game['player1'], True, game['bet'], game['bet'])
                update_game_stats(game['player2'], True, game['bet'], game['bet'])
                
                player1['game'] = None
                player2['game'] = None
                
                del tictactoe_games[game_id]
                save_data()
            
            board_display = '\n'.join([''.join(game['board'][i:i+3]) for i in range(0, 9, 3)])
            
            text = (
                f"⭕ ** КРЕСТИКИ-НОЛИКИ ** ❌\n\n"
                f"{board_display}\n\n"
                f"🤝 НИЧЬЯ! Ставки возвращены"
            )
            
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
            bot.answer_callback_query(call.id)
            return
        
        # Меняем игрока
        game['turn'] = game['player2'] if game['turn'] == game['player1'] else game['player1']
        
        # Обновляем клавиатуру
        markup = types.InlineKeyboardMarkup(row_width=3)
        buttons = []
        for i in range(9):
            if game['board'][i] == '⬜':
                buttons.append(types.InlineKeyboardButton("⬜", callback_data=f"ttt_{game_id}_{i}"))
            else:
                buttons.append(types.InlineKeyboardButton(game['board'][i], callback_data="no"))
        markup.add(*buttons)
        
        board_display = '\n'.join([''.join(game['board'][i:i+3]) for i in range(0, 9, 3)])
        
        bot.edit_message_text(
            f"⭕ ** КРЕСТИКИ-НОЛИКИ ** ❌\n\n"
            f"{board_display}\n\n"
            f"💰 Ставка: {format_number(game['bet'])}\n"
            f"Ход соперника...",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
        
        bot.answer_callback_query(call.id)
    
    # ---------------------- МИНЫ ----------------------
    elif call.data.startswith('mines_'):
        if user.get('game') is None or user['game'].get('type') != 'mines':
            bot.answer_callback_query(call.id, "❌ Игра не найдена!")
            return
        
        if call.data == 'mines_take':
            game = user['game']
            if game.get('stage') != 'playing':
                bot.answer_callback_query(call.id, "❌ Игра уже закончена!")
                return
            
            if game.get('steps', 0) == 0:
                bot.answer_callback_query(call.id, "❌ Открой хотя бы одну ячейку!")
                return
            
            with get_user_lock(user_id):
                multiplier = MINES_MULTIPLIERS[game['mines']][game['steps']]
                win_amount = int(game['bet'] * multiplier)
                user['balance'] += win_amount
                update_game_stats(user_id, True, game['bet'], win_amount)
                add_event_points(user_id, game['steps'] * 5)  # Добавляем очки эвента
                
                # Показываем поле
                field_display = []
                for i in range(25):
                    if game['field'][i] == '💣':
                        field_display.append('💣')
                    else:
                        field_display.append('💎' if game['opened'][i] else '⬜')
                
                field_rows = []
                for i in range(0, 25, 5):
                    field_rows.append(''.join(field_display[i:i+5]))
                
                text = (
                    f"💣 ** МИНЫ ** 💣\n\n"
                    f"{chr(10).join(field_rows)}\n\n"
                    f"💰 Ты забрал выигрыш!\n\n"
                    f"✅ Выигрыш: +{format_number(win_amount)} кредиксов\n"
                    f"💰 Баланс: {format_number(user['balance'])}"
                )
                user['game'] = None
                save_data()
            
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
            bot.answer_callback_query(call.id)
            return
        
        if call.data == 'mines_no':
            bot.answer_callback_query(call.id, "❌ Эта ячейка уже открыта!")
            return
        
        pos = int(call.data.split('_')[1])
        game = user['game']
        
        if game.get('stage') != 'playing':
            bot.answer_callback_query(call.id, "❌ Игра уже закончена!")
            return
        
        if game['opened'][pos]:
            bot.answer_callback_query(call.id, "❌ Эта ячейка уже открыта!")
            return
        
        with get_user_lock(user_id):
            game['opened'][pos] = True
            cell = game['field'][pos]
            
            if cell == '💣':
                # Проигрыш - ставка уже списана, ничего не возвращаем
                game['stage'] = 'lost'
                update_game_stats(user_id, False, game['bet'])
                
                # Показываем все мины
                field_display = []
                for i in range(25):
                    if game['field'][i] == '💣':
                        field_display.append('💣')
                    elif game['opened'][i]:
                        field_display.append('💎')
                    else:
                        field_display.append('⬜')
                
                field_rows = []
                for i in range(0, 25, 5):
                    field_rows.append(''.join(field_display[i:i+5]))
                
                text = (
                    f"💣 ** МИНЫ ** 💣\n\n"
                    f"{chr(10).join(field_rows)}\n\n"
                    f"💥 Ты нашёл мину!\n\n"
                    f"❌ Проигрыш: -{format_number(game['bet'])} кредиксов\n"
                    f"💰 Баланс: {format_number(user['balance'])}"
                )
                user['game'] = None
                bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
            else:
                game['steps'] += 1
                
                multiplier = MINES_MULTIPLIERS[game['mines']][game['steps']]
                potential_win = int(game['bet'] * multiplier)
                
                markup = types.InlineKeyboardMarkup(row_width=5)
                buttons = []
                for i in range(25):
                    if game['opened'][i]:
                        buttons.append(types.InlineKeyboardButton("💎", callback_data="mines_no"))
                    else:
                        buttons.append(types.InlineKeyboardButton("⬜", callback_data=f"mines_{i}"))
                markup.add(*buttons)
                markup.add(types.InlineKeyboardButton("💰 Забрать", callback_data="mines_take"))
                
                bot.edit_message_text(
                    f"💣 ** МИНЫ ** 💣\n\n"
                    f"Ставка: {format_number(game['bet'])}\n"
                    f"Мин: {game['mines']}\n"
                    f"Шагов: {game['steps']}\n"
                    f"Множитель: x{multiplier}\n"
                    f"Забрать сейчас: {format_number(potential_win)} кредиксов\n\n"
                    f"Открывай ячейки, но берегись мин!",
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=markup
                )
            
            save_data()
        bot.answer_callback_query(call.id)
    
    # ---------------------- ФУТБОЛ ----------------------
    elif call.data.startswith('football_'):
        parts = call.data.split('_')
        action = parts[1]
        bet = int(parts[2])
        
        if user.get('game') is None or user['game'].get('type') != 'football':
            bot.answer_callback_query(call.id, "❌ Игра не найдена!")
            return
        
        result = random.random() < 0.5  # 50% шанс гола
        
        with get_user_lock(user_id):
            if action == 'goal':
                if result:
                    win_amount = int(bet * 2)
                    user['balance'] += win_amount
                    update_game_stats(user_id, True, bet, win_amount)
                    user['football_goals'] = user.get('football_goals', 0) + 1
                    add_event_points(user_id, 20)  # Добавляем очки эвента
                    text = (
                        f"⚽ ** ФУТБОЛ ** ⚽\n\n"
                        f"🎉 ГОООЛ! Мяч в сетке!\n\n"
                        f"✅ Выигрыш: +{format_number(win_amount)} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
                else:
                    update_game_stats(user_id, False, bet)
                    text = (
                        f"⚽ ** ФУТБОЛ ** ⚽\n\n"
                        f"😢 Мимо ворот... Вратарь поймал мяч\n\n"
                        f"❌ Проигрыш: -{format_number(bet)} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
            else:  # miss
                if not result:
                    win_amount = int(bet * 2)
                    user['balance'] += win_amount
                    update_game_stats(user_id, True, bet, win_amount)
                    add_event_points(user_id, 20)  # Добавляем очки эвента
                    text = (
                        f"⚽ ** ФУТБОЛ ** ⚽\n\n"
                        f"🎉 Ты выбрал МИМО и угадал! Вратарь ошибся!\n\n"
                        f"✅ Выигрыш: +{format_number(win_amount)} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
                else:
                    update_game_stats(user_id, False, bet)
                    text = (
                        f"⚽ ** ФУТБОЛ ** ⚽\n\n"
                        f"😢 Гол! Ты не угадал\n\n"
                        f"❌ Проигрыш: -{format_number(bet)} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
            
            user['game'] = None
            save_data()
        
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    # ---------------------- БАСКЕТБОЛ ----------------------
    elif call.data.startswith('basketball_'):
        parts = call.data.split('_')
        action = parts[1]
        bet = int(parts[2])
        
        if user.get('game') is None or user['game'].get('type') != 'basketball':
            bot.answer_callback_query(call.id, "❌ Игра не найдена!")
            return
        
        result = random.random() < 0.4  # 40% шанс гола
        
        with get_user_lock(user_id):
            if action == 'goal':
                if result:
                    win_amount = int(bet * 2.5)
                    user['balance'] += win_amount
                    update_game_stats(user_id, True, bet, win_amount)
                    user['basketball_goals'] = user.get('basketball_goals', 0) + 1
                    add_event_points(user_id, 25)  # Добавляем очки эвента
                    text = (
                        f"🏀 ** БАСКЕТБОЛ ** 🏀\n\n"
                        f"🎉 СВИШ! Точное попадание!\n\n"
                        f"✅ Выигрыш: +{format_number(win_amount)} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
                else:
                    update_game_stats(user_id, False, bet)
                    text = (
                        f"🏀 ** БАСКЕТБОЛ ** 🏀\n\n"
                        f"😢 Мимо кольца... Неудачный бросок\n\n"
                        f"❌ Проигрыш: -{format_number(bet)} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
            else:  # miss
                if not result:
                    win_amount = int(bet * 2.5)
                    user['balance'] += win_amount
                    update_game_stats(user_id, True, bet, win_amount)
                    add_event_points(user_id, 25)  # Добавляем очки эвента
                    text = (
                        f"🏀 ** БАСКЕТБОЛ ** 🏀\n\n"
                        f"🎉 Ты выбрал МИМО и угадал! Мяч пролетел мимо!\n\n"
                        f"✅ Выигрыш: +{format_number(win_amount)} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
                else:
                    update_game_stats(user_id, False, bet)
                    text = (
                        f"🏀 ** БАСКЕТБОЛ ** 🏀\n\n"
                        f"😢 Попадание! Ты не угадал\n\n"
                        f"❌ Проигрыш: -{format_number(bet)} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
            
            user['game'] = None
            save_data()
        
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    # ---------------------- БАШНЯ ----------------------
    elif call.data.startswith('tower_'):
        if user.get('game') is None or user['game'].get('type') != 'tower':
            bot.answer_callback_query(call.id, "❌ Игра не найдена!")
            return
        
        game = user['game']
        
        if call.data == 'tower_take':
            if game.get('level', 0) == 0:
                bot.answer_callback_query(call.id, "❌ Поднимись хотя бы на 1 этаж!")
                return
            
            with get_user_lock(user_id):
                multiplier = game['multipliers'][game['level']]
                win_amount = int(game['bet'] * multiplier)
                user['balance'] += win_amount
                update_game_stats(user_id, True, game['bet'], win_amount)
                add_event_points(user_id, game['level'] * 10)  # Добавляем очки эвента
                
                if game['level'] > user.get('tower_record', 0):
                    user['tower_record'] = game['level']
                
                text = (
                    f"🗼 ** БАШНЯ ** 🗼\n\n"
                    f"💰 Ты забрал выигрыш на этаже {game['level']}!\n\n"
                    f"✅ Выигрыш: +{format_number(win_amount)} кредиксов\n"
                    f"💰 Баланс: {format_number(user['balance'])}"
                )
                user['game'] = None
                save_data()
            
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
            bot.answer_callback_query(call.id)
        
        elif call.data == 'tower_up':
            if game.get('level', 0) >= 10:
                bot.answer_callback_query(call.id, "❌ Ты уже на вершине!")
                return
            
            with get_user_lock(user_id):
                # Шанс проигрыша зависит от сложности
                win_chance = 0.9 - (game['difficulty'] * 0.1) - (game['level'] * 0.02)
                
                if random.random() < win_chance:
                    game['level'] += 1
                    multiplier = game['multipliers'][game['level']]
                    potential_win = int(game['bet'] * multiplier)
                    
                    markup = types.InlineKeyboardMarkup()
                    markup.add(
                        types.InlineKeyboardButton("⬆️ ВЗОЙТИ", callback_data="tower_up"),
                        types.InlineKeyboardButton("💰 ЗАБРАТЬ", callback_data="tower_take")
                    )
                    
                    bot.edit_message_text(
                        f"🗼 ** БАШНЯ ** 🗼\n\n"
                        f"Ставка: {format_number(game['bet'])}\n"
                        f"Сложность: {game['difficulty']}/5\n"
                        f"Этаж: {game['level']}/10\n"
                        f"Множитель: x{multiplier}\n"
                        f"Забрать: {format_number(potential_win)}\n\n"
                        f"Ты поднялся выше!",
                        call.message.chat.id,
                        call.message.message_id,
                        reply_markup=markup
                    )
                else:
                    update_game_stats(user_id, False, game['bet'])
                    
                    if game['level'] > user.get('tower_record', 0):
                        user['tower_record'] = game['level']
                    
                    text = (
                        f"🗼 ** БАШНЯ ** 🗼\n\n"
                        f"💥 Башня рухнула на этаже {game['level']}!\n\n"
                        f"❌ Проигрыш: -{format_number(game['bet'])} кредиксов\n"
                        f"💰 Баланс: {format_number(user['balance'])}"
                    )
                    user['game'] = None
                    bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
                
                save_data()
            bot.answer_callback_query(call.id)
    
    elif call.data == 'no':
        bot.answer_callback_query(call.id, "⛔ Эта клетка занята")

# ====================== ОБРАБОТЧИК ЗАВЕРШЕНИЯ ======================
def signal_handler(signum, frame):
    print("\n" + "="*50)
    print("⏳ Завершение работы бота...")
    cleanup_all_timers()
    save_data()
    print("✅ Данные сохранены")
    print("👋 Бот остановлен")
    print("="*50)
    sys.exit(0)

def cleanup_all_timers():
    with data_lock:
        for user_id in list(crash_update_timers.keys()):
            try:
                crash_update_timers[user_id].cancel()
            except:
                pass
        for user_id in list(game_timers.keys()):
            try:
                game_timers[user_id].cancel()
            except:
                pass
        crash_update_timers.clear()
        game_timers.clear()

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

# ====================== ЗАПУСК БОТА ======================
if __name__ == '__main__':
    load_data()
    print("=" * 50)
    print("✅ БОТ ЗАПУЩЕН!")
    print("=" * 50)
    print("📋 НОВЫЕ СИСТЕМЫ:")
    print("  • 🏦 Банк (кредиты до 150k, депозиты 5%/час)")
    print("  • 📱 Телефон (микрозаймы до 10k)")
    print("  • 🐾 Питомцы (3 вида, 3 редкости)")
    print("  • 💼 Бизнес (4 вида с прокачкой)")
    print("  • 🏰 Кланы")
    print("  • 💎 Алмазы")
    print("  • 🎰 Лотерея")
    print("  • 📅 Ежедневный бонус (15000 + стрик)")
    print("  • 💰 Чеки")
    print("  • 🎫 Промокоды")
    print("  • 👥 Реферальная система (35000 за друга)")
    print("  • 🏆 Достижения (10 штук)")
    print("  • 👤 Профиль игрока")
    print("  • 💱 Обменник валют")
    print("  • 🎉 Эвент в честь открытия")
    print("  • 👑 Админ панель")
    print("=" * 50)
    print("📋 НОВЫЕ ИГРЫ:")
    print("  • ⚽ Футбол (ставка, угадай гол/мимо)")
    print("  • 🏀 Баскетбол (ставка, угадай гол/мимо)")
    print("  • 🗼 Башня (ставка, поднимайся выше)")
    print("  • 🎳 Боулинг")
    print("  • 💣 Мины")
    print("  • 🐸 КВАК")
    print("  • ⭕ Крестики-нолики")
    print("  • 🪙 Орёл/Решка")
    print("=" * 50)
    print("📋 КОМАНДЫ БЕЗ /:")
    print("  • б - баланс")
    print("  • донат - информация о донате")
    print("  • помощь - помощь")
    print("  • профиль - твой профиль")
    print("  • достижения - список достижений")
    print("  • рефералы - реферальная система")
    print("  • обменник - обмен валют")
    print("  • эвент - информация об эвенте")
    print("  • футбол [ставка] - игра")
    print("  • баскетбол [ставка] - игра")
    print("  • башня [ставка] [сложность] - игра")
    print("  • орёл [ставка] - игра")
    print("  • квак [ставка] - игра")
    print("  • боулинг [ставка] - игра")
    print("  • мины [ставка] - игра")
    print("  • крестики [@ник] [ставка] - игра")
    print("=" * 50)
    print("👑 АДМИН КОМАНДЫ:")
    print("  • /admin - админ панель")
    print("  • /admin_stats - статистика")
    print("  • /create_promo [код] [сумма] [кол-во] [текст]")
    print("  • /ban [id] - забанить")
    print("  • /give [id] [сумма] - выдать")
    print("=" * 50)
    
    try:
        bot.infinity_polling()
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        cleanup_all_timers()
        save_data()