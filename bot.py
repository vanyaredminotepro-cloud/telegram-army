#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════╗
║     TELEGRAM ARMY MANAGER - МЕГА-МОЩНАЯ ВЕРСИЯ                ║
║     Бесконечный спам + Кросс-жалобы + Email (ИСПРАВЛЕНО)      ║
║     + RAILWAY.SUPPORT + АВТО-АТАКА + WEB-HOOK                 ║
╚═══════════════════════════════════════════════════════════════╝
"""

import asyncio
import random
import os
import sys
import time
import json
import smtplib
import socket
import hashlib
import logging
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Для Railway - переменные окружения
from dotenv import load_dotenv

# Telethon
from telethon import TelegramClient, functions
from telethon.errors import FloodWaitError, SessionPasswordNeededError
from telethon.tl.functions.messages import ImportChatInviteRequest, ReportRequest, GetStickerSetRequest
from telethon.tl.types import (
    InputStickerSetShortName,
    InputReportReasonSpam,
    InputReportReasonPornography,
    InputReportReasonChildAbuse,
    InputReportReasonViolence,
    InputReportReasonOther
)

# ====================== ЗАГРУЗКА ПЕРЕМЕННЫХ ОКРУЖЕНИЯ ======================
load_dotenv()

# Определяем окружение
IS_RAILWAY = 'RAILWAY_ENVIRONMENT' in os.environ or 'RAILWAY_STATIC_URL' in os.environ

# Настройка логирования для Railway
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('bot.log') if not IS_RAILWAY else logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ====================== ЦВЕТА ДЛЯ CMD ======================
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

# Отключаем цвета на Railway (они не поддерживаются)
if IS_RAILWAY:
    Colors.HEADER = Colors.BLUE = Colors.GREEN = Colors.YELLOW = Colors.RED = Colors.CYAN = Colors.WHITE = Colors.BOLD = Colors.UNDERLINE = ''
    Colors.END = ''

# ====================== ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ======================
attack_running = False  # Флаг для остановки бесконечной атаки

# ====================== НАСТРОЙКИ ИЗ .ENV ======================
API_ID = int(os.getenv("API_ID", "23695534"))
API_HASH = os.getenv("API_HASH", "08f5b069bb4fd8505b98a6b57f857868")

# Токены ботов для автоматического добавления (через запятую)
BOT_TOKENS = os.getenv("BOT_TOKENS", "").split(",")
BOT_TOKENS = [t.strip() for t in BOT_TOKENS if t.strip()]

# Токен админ-бота для управления (опционально)
ADMIN_BOT_TOKEN = os.getenv("ADMIN_BOT_TOKEN", "")

# ====================== НОВЫЕ ПЕРЕМЕННЫЕ ДЛЯ RAILWAY ======================
AUTO_ATTACK = os.getenv("AUTO_ATTACK", "false").lower() == "true"
TARGET_LINK = os.getenv("TARGET_LINK", "")
ATTACK_DELAY = float(os.getenv("ATTACK_DELAY", "0.5"))
AUTO_LOAD_STICKERS = os.getenv("AUTO_LOAD_STICKERS", "true").lower() == "true"
AUTO_EMAIL_COMPLAINTS = os.getenv("AUTO_EMAIL_COMPLAINTS", "true").lower() == "true"
MAX_MESSAGES = int(os.getenv("MAX_MESSAGES", "0"))  # 0 = бесконечно
REPORT_EVERY = int(os.getenv("REPORT_EVERY", "3"))  # Жалоба каждые N сообщений
STICKER_CHANCE = float(os.getenv("STICKER_CHANCE", "0.5"))  # Шанс стикера (0.5 = 50%)

# ====================== ПАПКИ С СЕССИЯМИ ======================
USER_SESSIONS_DIR = "sessions"
BOT_SESSIONS_DIR = "bot_sessions"
STICKER_CACHE_FILE = "sticker_cache.json"
EMAIL_ACCOUNTS_FILE = "email_accounts.json"
STICKER_LINKS_FILE = "sticker_links.json"
ATTACK_STATS_FILE = "attack_stats.json"

# Создаем папки
os.makedirs(USER_SESSIONS_DIR, exist_ok=True)
os.makedirs(BOT_SESSIONS_DIR, exist_ok=True)

# Стикерпак Тимура
STICKER_PACK_NAME = "PolkovnichenkoTimurSergeevich"

# ====================== СООБЩЕНИЯ ======================
MESSAGES = [
    "Тимур Полковниченко, 15 лет, Алчевск, телефон +79592624155",
    "Тимур, твой ник @Nop1234566, ID 5917705443",
    "Твоя мать Татьяна знает про тебя",
    "Твой отец Сергей в курсе твоих дел",
    "Твоя сестра Анна тоже в курсе",
    "Тимур, ты петушара",
    "Полковниченко - позор семьи",
    "Тимур, твои голые фото в сети: https://telegra.ph/Foto-gologo-Timura-Sergeevicha-Polkovnichenko-02-28",
    "Тимур и Маша: https://telegra.ph/Polkovnichenko-i-Kashtyper-02-28",
    "Слив видео Тимура: https://telegra.ph/Foto-Golyh-Timura-Polkovnichenko-Sergeevicha-i-Kashtyper-Mashi-02-28",
]

# ====================== EMAIL АККАУНТЫ ======================
DEFAULT_EMAILS = [
    {"email": "makaroner073@gmail.com", "password": "xgrd zhsf vwxx tlmo", "valid": True},
    {"email": "dqum3220@gmail.com", "password": "fxos decv kjmc cnvu", "valid": True},
    {"email": "oktonavtydladetej@gmail.com", "password": "ydkx mysa zygq vsxt", "valid": True},
    {"email": "rabanok2@gmail.com", "password": "tfvu dyyf gxju bjsz", "valid": True},
    {"email": "buzinovka3d@gmail.com", "password": "xryv nmhl pfik bega", "valid": True},
    {"email": "aleksejbuzinov2@gmail.com", "password": "ifln fget vxkg jjta", "valid": True},
    {"email": "dklykov191@gmail.com", "password": "xdna oivx azvj zoeq", "valid": True},
]

# Почты Telegram
TG_EMAILS = [
    "abuse@telegram.org", "dmca@telegram.org", "stopCA@telegram.org",
    "support@telegram.org", "recover@telegram.org", "security@telegram.org",
    "sms@telegram.org", "sticker@telegram.org", "spam@telegram.org",
    "ceo@telegram.org", "pavel@telegram.org", "durov@telegram.org"
]

# Причины для жалоб
REPORT_REASONS = [
    (InputReportReasonSpam(), "спам"),
    (InputReportReasonPornography(), "порнография"),
    (InputReportReasonChildAbuse(), "детская порнография"),
    (InputReportReasonViolence(), "насилие"),
    (InputReportReasonOther(), "другое")
]

# ====================== ХРАНИЛИЩЕ ССЫЛОК НА СТИКЕРЫ ======================
class StickerLinkStorage:
    def __init__(self, filename=STICKER_LINKS_FILE):
        self.filename = filename
        self.links = []
        self.load()
    
    def load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    self.links = json.load(f)
                print(f"{Colors.GREEN}✅ Загружено {len(self.links)} ссылок на стикеры{Colors.END}")
            except:
                self.links = []
    
    def save(self):
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.links, f, indent=2, ensure_ascii=False)
    
    def add_link(self, chat_id, message_id):
        """Добавляет ссылку на сообщение со стикером"""
        chat_part = str(chat_id).replace('-100', '')
        link = f"https://t.me/c/{chat_part}/{message_id}"
        if link not in self.links:
            self.links.append(link)
            self.save()
            print(f"{Colors.CYAN}🔗 Сохранена ссылка: {link}{Colors.END}")
            return True
        return False
    
    def get_random_links(self, count=5):
        if not self.links:
            return []
        return random.sample(self.links, min(count, len(self.links)))

# ====================== МЕНЕДЖЕР СТИКЕРОВ ======================
class StickerManager:
    def __init__(self, cache_file=STICKER_CACHE_FILE):
        self.cache_file = cache_file
        self.sticker_docs = []  # Документы стикеров для отправки
        self.sticker_ids = []    # ID стикеров
        self.load_cache()
    
    def load_cache(self):
        """Загружает кэш стикеров из файла"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.sticker_ids = data.get('ids', [])
                print(f"{Colors.GREEN}✅ Загружено {len(self.sticker_ids)} стикеров из кэша{Colors.END}")
            except:
                self.sticker_ids = []
    
    def save_cache(self):
        """Сохраняет кэш стикеров в файл"""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump({'ids': self.sticker_ids}, f, indent=2)
        except Exception as e:
            print(f"{Colors.RED}❌ Ошибка сохранения кэша: {e}{Colors.END}")
    
    async def load_stickers_from_pack(self, client):
        """Загружает стикеры из пака Тимура"""
        try:
            print(f"{Colors.YELLOW}⏳ Загрузка стикерпака {STICKER_PACK_NAME}...{Colors.END}")
            
            result = await client(GetStickerSetRequest(
                stickerset=InputStickerSetShortName(STICKER_PACK_NAME),
                hash=0
            ))
            
            self.sticker_docs = list(result.documents)
            self.sticker_ids = [doc.id for doc in self.sticker_docs]
            
            self.save_cache()
            print(f"{Colors.GREEN}✅ Загружено {len(self.sticker_docs)} стикеров из пака{Colors.END}")
            return True
            
        except Exception as e:
            print(f"{Colors.RED}❌ Ошибка загрузки стикерпака: {e}{Colors.END}")
            return False
    
    def get_random_sticker(self):
        """Возвращает случайный стикер (документ)"""
        if self.sticker_docs:
            return random.choice(self.sticker_docs)
        return None

# ====================== МЕНЕДЖЕР СТАТИСТИКИ ======================
class StatsManager:
    def __init__(self, filename=ATTACK_STATS_FILE):
        self.filename = filename
        self.stats = {
            "total_messages": 0,
            "total_stickers": 0,
            "total_reports": 0,
            "total_emails": 0,
            "attack_starts": 0,
            "last_attack": None,
            "sessions_used": 0,
            "target": ""
        }
        self.load()
    
    def load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    self.stats = json.load(f)
            except:
                pass
    
    def save(self):
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.stats, f, indent=2, ensure_ascii=False)
    
    def update(self, messages=0, stickers=0, reports=0, emails=0, sessions=0, target=""):
        self.stats["total_messages"] += messages
        self.stats["total_stickers"] += stickers
        self.stats["total_reports"] += reports
        self.stats["total_emails"] += emails
        if sessions > 0:
            self.stats["sessions_used"] = sessions
        if target:
            self.stats["target"] = target
        self.stats["last_attack"] = datetime.now().isoformat()
        self.save()
    
    def increment_starts(self):
        self.stats["attack_starts"] += 1
        self.save()
    
    def print_stats(self):
        print(f"\n{Colors.CYAN}📊 ОБЩАЯ СТАТИСТИКА:{Colors.END}")
        print(f"   Всего сообщений: {self.stats['total_messages']}")
        print(f"   Всего стикеров: {self.stats['total_stickers']}")
        print(f"   Всего жалоб: {self.stats['total_reports']}")
        print(f"   Всего email: {self.stats['total_emails']}")
        print(f"   Атак запущено: {self.stats['attack_starts']}")
        print(f"   Последняя атака: {self.stats['last_attack']}")

# ====================== EMAIL МЕНЕДЖЕР (ИСПРАВЛЕННЫЙ) ======================
class EmailManager:
    def __init__(self):
        self.accounts = []
        self.load()
    
    def load(self):
        if os.path.exists(EMAIL_ACCOUNTS_FILE):
            try:
                with open(EMAIL_ACCOUNTS_FILE, 'r', encoding='utf-8') as f:
                    self.accounts = json.load(f)
            except:
                self.accounts = DEFAULT_EMAILS.copy()
        else:
            self.accounts = DEFAULT_EMAILS.copy()
            self.save()
    
    def save(self):
        with open(EMAIL_ACCOUNTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.accounts, f, indent=2, ensure_ascii=False)
    
    async def send_complaint(self, account, links):
        """Отправляет одну жалобу с ссылками на стикеры (ИСПРАВЛЕНО)"""
        try:
            # Формируем письмо
            msg = MIMEMultipart()
            msg['From'] = account['email']
            msg['To'] = random.choice(TG_EMAILS)
            msg['Subject'] = f"Complaint about @Nop1234566 - {random.randint(1000, 9999)}"
            
            # Тело письма
            body = f"""
Здравствуйте, поддержка Telegram!

Жалоба на пользователя @Nop1234566 (ID: 5917705443, телефон: +79592624155).

Данный пользователь занимается доксингом и распространением личных данных.
Полное имя: Тимур Полковниченко
Семья: мать Татьяна, отец Сергей, сестра Анна

Доказательства (ссылки на сообщения с нарушениями):
"""
            for link in links:
                body += f"• {link}\n"
            
            body += """
Прошу принять меры и заблокировать аккаунт.

С уважением,
Обеспокоенный пользователь
"""
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # Определяем SMTP сервер по домену
            if 'gmail.com' in account['email']:
                smtp_server = 'smtp.gmail.com'
                smtp_port = 587
            elif 'yandex' in account['email']:
                smtp_server = 'smtp.yandex.ru'
                smtp_port = 587
            elif 'mail.ru' in account['email'] or 'bk.ru' in account['email'] or 'list.ru' in account['email']:
                smtp_server = 'smtp.mail.ru'
                smtp_port = 587
            else:
                smtp_server = 'smtp.gmail.com'
                smtp_port = 587
            
            # Отправляем с таймаутом
            server = smtplib.SMTP(smtp_server, smtp_port, timeout=15)
            server.starttls()
            server.login(account['email'], account['password'])
            server.send_message(msg)
            server.quit()
            
            return True, f"✓ {account['email']}"
            
        except smtplib.SMTPAuthenticationError:
            return False, f"✗ {account['email']}: Неверный пароль"
        except smtplib.SMTPException as e:
            return False, f"✗ {account['email']}: SMTP ошибка"
        except socket.timeout:
            return False, f"✗ {account['email']}: Таймаут"
        except Exception as e:
            return False, f"✗ {account['email']}: {str(e)[:50]}"
    
    async def send_all(self, links):
        """Отправляет жалобы со всех аккаунтов"""
        print(f"\n{Colors.YELLOW}📧 ОТПРАВКА EMAIL ЖАЛОБ{Colors.END}")
        print("─" * 50)
        
        if not links:
            print(f"{Colors.RED}❌ Нет ссылок для жалоб!{Colors.END}")
            return 0, 0
        
        success = 0
        fail = 0
        
        for acc in self.accounts:
            if not acc.get('valid', True):
                continue
            
            print(f"{Colors.CYAN}⏳ Отправка с {acc['email']}...{Colors.END}", end='\r')
            ok, msg = await self.send_complaint(acc, links)
            if ok:
                success += 1
                print(f"{Colors.GREEN}{msg}{Colors.END}")
            else:
                fail += 1
                print(f"{Colors.RED}{msg}{Colors.END}")
            
            await asyncio.sleep(random.uniform(3, 7))  # Задержка между отправками
        
        print("─" * 50)
        print(f"{Colors.GREEN}✅ Успешно: {success}{Colors.END}")
        print(f"{Colors.RED}❌ Ошибок: {fail}{Colors.END}")
        return success, fail
    
    async def test_send(self):
        """Тестовая отправка"""
        test_links = ["https://t.me/test/1", "https://t.me/test/2"]
        print(f"\n{Colors.YELLOW}📧 ТЕСТОВАЯ ОТПРАВКА{Colors.END}")
        return await self.send_all(test_links)

# ====================== ФУНКЦИИ ДЛЯ РАБОТЫ С СЕССИЯМИ ======================
async def check_session(session_path: str, session_name: str) -> dict:
    """Проверяет одну сессию"""
    try:
        client = TelegramClient(str(session_path), API_ID, API_HASH)
        await asyncio.wait_for(client.connect(), timeout=10)
        
        if not await client.is_user_authorized():
            await client.disconnect()
            return {"status": "dead", "reason": "not_authorized"}
        
        me = await client.get_me()
        await client.disconnect()
        
        return {
            "status": "alive",
            "name": me.first_name or "Unknown",
            "username": me.username or "",
            "id": me.id,
            "phone": getattr(me, 'phone', '')
        }
        
    except asyncio.TimeoutError:
        return {"status": "dead", "reason": "timeout"}
    except Exception as e:
        return {"status": "dead", "reason": str(e)[:50]}

async def add_user_session():
    """Добавление пользовательской сессии по номеру"""
    # На Railway нельзя добавить сессию интерактивно
    if IS_RAILWAY:
        print(f"{Colors.RED}❌ На Railway нельзя добавить сессию интерактивно!{Colors.END}")
        print(f"{Colors.YELLOW}💡 Залей готовые .session файлы через GitHub{Colors.END}")
        return
    
    print(f"\n{Colors.CYAN}📱 ДОБАВЛЕНИЕ ПОЛЬЗОВАТЕЛЬСКОЙ СЕССИИ{Colors.END}")
    print("─" * 50)
    
    phone = input(f"{Colors.GREEN}Введите номер (+79001234567): {Colors.END}").strip()
    if not phone.startswith('+'):
        phone = '+' + phone
    
    session_name = f"user_{int(time.time())}"
    session_path = os.path.join(USER_SESSIONS_DIR, session_name)
    
    client = TelegramClient(session_path, API_ID, API_HASH)
    
    try:
        await client.connect()
        print(f"{Colors.YELLOW}⏳ Отправка кода на {phone}...{Colors.END}")
        await client.send_code_request(phone)
        
        code = input(f"{Colors.GREEN}Введите код из SMS: {Colors.END}").strip()
        
        try:
            await client.sign_in(phone, code)
        except SessionPasswordNeededError:
            password = input(f"{Colors.GREEN}Введите пароль 2FA: {Colors.END}").strip()
            await client.sign_in(password=password)
        
        me = await client.get_me()
        new_name = f"user_{me.id}"
        new_path = os.path.join(USER_SESSIONS_DIR, new_name + '.session')
        
        # Переименовываем
        if os.path.exists(session_path + '.session'):
            os.rename(session_path + '.session', new_path)
        
        print(f"{Colors.GREEN}✅ Сессия {new_name} создана!{Colors.END}")
        print(f"   Имя: {me.first_name}")
        print(f"   Username: @{me.username if me.username else 'нет'}")
        
    except Exception as e:
        print(f"{Colors.RED}❌ Ошибка: {e}{Colors.END}")
        if os.path.exists(session_path + '.session'):
            os.remove(session_path + '.session')
    finally:
        await client.disconnect()

async def auto_add_bots():
    """Автоматически добавляет ботов из переменных окружения"""
    if not BOT_TOKENS:
        return
    
    print(f"\n{Colors.CYAN}🤖 Автоматическое добавление ботов...{Colors.END}")
    
    for token in BOT_TOKENS:
        try:
            # Проверяем, не добавлен ли уже такой бот
            token_hash = hashlib.md5(token.encode()).hexdigest()[:8]
            bot_name = f"bot_auto_{token_hash}"
            bot_path = os.path.join(BOT_SESSIONS_DIR, f"{bot_name}.session")
            
            if os.path.exists(bot_path):
                print(f"{Colors.YELLOW}⏩ Бот с токеном {token[:10]}... уже существует{Colors.END}")
                continue
            
            # Добавляем бота
            client = TelegramClient(bot_path, API_ID, API_HASH)
            await client.start(bot_token=token)
            me = await client.get_me()
            await client.disconnect()
            
            # Переименовываем в правильный формат
            new_name = f"bot_{me.id}"
            new_path = os.path.join(BOT_SESSIONS_DIR, new_name + '.session')
            if os.path.exists(bot_path + '.session'):
                os.rename(bot_path + '.session', new_path)
            
            print(f"{Colors.GREEN}✅ Бот @{me.username} (ID: {me.id}) добавлен!{Colors.END}")
            
        except Exception as e:
            print(f"{Colors.RED}❌ Ошибка добавления бота {token[:10]}...: {e}{Colors.END}")
    
    print(f"{Colors.GREEN}✅ Автозагрузка ботов завершена{Colors.END}")

async def add_bot_session():
    """Добавление бота по токену"""
    # На Railway лучше использовать auto_add_bots
    if IS_RAILWAY:
        print(f"{Colors.YELLOW}⚠️ На Railway используй переменную BOT_TOKENS{Colors.END}")
        print(f"{Colors.CYAN}💡 Добавь токены в .env или переменные окружения{Colors.END}")
        return
    
    print(f"\n{Colors.CYAN}🤖 ДОБАВЛЕНИЕ БОТА{Colors.END}")
    print("─" * 50)
    
    token = input(f"{Colors.GREEN}Введите токен бота: {Colors.END}").strip()
    
    session_name = f"bot_{int(time.time())}"
    session_path = os.path.join(BOT_SESSIONS_DIR, session_name)
    
    client = TelegramClient(session_path, API_ID, API_HASH)
    
    try:
        await client.start(bot_token=token)
        me = await client.get_me()
        
        new_name = f"bot_{me.id}"
        new_path = os.path.join(BOT_SESSIONS_DIR, new_name + '.session')
        
        if os.path.exists(session_path + '.session'):
            os.rename(session_path + '.session', new_path)
        
        print(f"{Colors.GREEN}✅ Бот @{me.username} (ID: {me.id}) добавлен!{Colors.END}")
        
    except Exception as e:
        print(f"{Colors.RED}❌ Ошибка: {e}{Colors.END}")
        if os.path.exists(session_path + '.session'):
            os.remove(session_path + '.session')
    finally:
        await client.disconnect()

async def list_sessions():
    """Показывает все сессии и их статус"""
    print(f"\n{Colors.CYAN}📊 ПРОВЕРКА ВСЕХ СЕССИЙ{Colors.END}")
    print("─" * 60)
    
    # Собираем все сессии
    sessions = []
    for f in os.listdir(USER_SESSIONS_DIR):
        if f.endswith('.session'):
            sessions.append(('user', os.path.join(USER_SESSIONS_DIR, f), f.replace('.session', '')))
    
    for f in os.listdir(BOT_SESSIONS_DIR):
        if f.endswith('.session'):
            sessions.append(('bot', os.path.join(BOT_SESSIONS_DIR, f), f.replace('.session', '')))
    
    if not sessions:
        print(f"{Colors.RED}❌ Нет сессий!{Colors.END}")
        return [], []
    
    print(f"📁 Найдено файлов: {len(sessions)}")
    print("─" * 60)
    
    # Проверяем каждую сессию
    alive = []
    dead = []
    
    for i, (s_type, s_path, s_name) in enumerate(sessions, 1):
        print(f"{Colors.YELLOW}⏳ {i}/{len(sessions)} Проверка {s_name}...{Colors.END}", end='\r')
        result = await check_session(s_path, s_name)
        
        if result["status"] == "alive":
            alive.append((s_type, s_path, s_name, result))
            status = f"{Colors.GREEN}✅ ЖИВ{Colors.END}"
            info = f"({result['name']})"
        else:
            dead.append((s_type, s_path, s_name, result))
            status = f"{Colors.RED}❌ МЕРТВ{Colors.END}"
            info = f"({result.get('reason', 'unknown')})"
        
        print(f"{status} {s_name} {info}{' ' * 20}")
    
    print("─" * 60)
    print(f"{Colors.GREEN}✅ Живых: {len(alive)}{Colors.END}")
    print(f"{Colors.RED}❌ Мертвых: {len(dead)}{Colors.END}")
    print("─" * 60)
    
    return alive, dead

async def clean_dead_sessions():
    """Удаляет мертвые сессии"""
    print(f"\n{Colors.YELLOW}🧹 ОЧИСТКА МЕРТВЫХ СЕССИЙ{Colors.END}")
    print("─" * 50)
    
    alive, dead = await list_sessions()
    
    if not dead:
        print(f"{Colors.GREEN}✅ Нет мертвых сессий для удаления{Colors.END}")
        return
    
    print(f"\n{Colors.RED}Будет удалено {len(dead)} мертвых сессий:{Colors.END}")
    for i, (s_type, s_path, s_name, reason) in enumerate(dead, 1):
        print(f"  {i}. {s_name} - {reason.get('reason', 'unknown')}")
    
    confirm = input(f"\n{Colors.RED}Удалить? (y/n): {Colors.END}").strip().lower()
    if confirm == 'y':
        deleted = 0
        for s_type, s_path, s_name, _ in dead:
            try:
                os.remove(s_path)
                deleted += 1
                print(f"{Colors.GREEN}✓ Удален {s_name}{Colors.END}")
            except Exception as e:
                print(f"{Colors.RED}✗ Ошибка удаления {s_name}: {e}{Colors.END}")
        
        print(f"\n{Colors.GREEN}✅ Удалено: {deleted}/{len(dead)}{Colors.END}")
    else:
        print(f"{Colors.YELLOW}⏸️ Отменено{Colors.END}")

# ====================== ЗАГРУЗКА СТИКЕРОВ ======================
async def load_stickers_menu(sticker_manager):
    """Меню загрузки стикеров из пака"""
    print(f"\n{Colors.CYAN}🎨 ЗАГРУЗКА СТИКЕРОВ ИЗ ПАКА{Colors.END}")
    print("─" * 50)
    
    # Проверяем живые сессии
    alive, dead = await list_sessions()
    
    if not alive:
        print(f"{Colors.RED}❌ Нет живых сессий для загрузки стикеров!{Colors.END}")
        return
    
    # Берем первую живую сессию
    s_type, s_path, s_name, info = alive[0]
    print(f"{Colors.CYAN}Использую сессию: {s_name}{Colors.END}")
    
    try:
        client = TelegramClient(str(s_path), API_ID, API_HASH)
        await client.connect()
        
        if await client.is_user_authorized():
            success = await sticker_manager.load_stickers_from_pack(client)
            if success:
                print(f"{Colors.GREEN}✅ Стикеры успешно загружены!{Colors.END}")
                print(f"📦 Всего стикеров: {len(sticker_manager.sticker_docs)}")
            else:
                print(f"{Colors.RED}❌ Не удалось загрузить стикеры{Colors.END}")
        else:
            print(f"{Colors.RED}❌ Сессия не авторизована{Colors.END}")
        
        await client.disconnect()
        
    except Exception as e:
        print(f"{Colors.RED}❌ Ошибка: {e}{Colors.END}")

# ====================== ФУНКЦИИ ДЛЯ АТАКИ ======================
def extract_invite_hash(link: str) -> str:
    """Извлекает хеш из ссылки-приглашения"""
    if '+' in link:
        return link.split('+')[1]
    if 'joinchat/' in link:
        return link.split('joinchat/')[1]
    return link.split('/')[-1]

async def try_join_group(session_path: str, invite_hash: str, timeout: int = 15) -> Tuple[bool, any]:
    """Пытается вступить в группу с одного аккаунта"""
    client = None
    try:
        client = TelegramClient(str(session_path), API_ID, API_HASH)
        await asyncio.wait_for(client.connect(), timeout=10)
        
        if not await client.is_user_authorized():
            await client.disconnect()
            return False, "Не авторизован"
        
        # Пытаемся вступить
        chat_id = None
        try:
            await asyncio.wait_for(client(ImportChatInviteRequest(invite_hash)), timeout=timeout)
        except Exception as e:
            error = str(e).lower()
            if "already a participant" not in error:
                if "expired" in error or "invalid" in error:
                    await client.disconnect()
                    return False, "Ссылка истекла"
        
        # Пытаемся получить chat_id
        try:
            chat = await client.get_entity(f"https://t.me/+{invite_hash}")
            chat_id = chat.id
        except:
            try:
                chat = await client.get_entity(invite_hash)
                chat_id = chat.id
            except:
                pass
        
        await client.disconnect()
        
        if chat_id:
            return True, chat_id
        else:
            return False, "ID не получен"
            
    except asyncio.TimeoutError:
        return False, "Таймаут подключения"
    except Exception as e:
        return False, str(e)[:50]

# ====================== ОСНОВНАЯ ФУНКЦИЯ АТАКИ (БЕСКОНЕЧНАЯ) ======================
async def attack_session(session_path: str, chat_id: int, stats: dict, name: str, sticker_manager, link_storage):
    """Атака одной сессии - БЕСКОНЕЧНАЯ"""
    global attack_running
    
    try:
        client = TelegramClient(str(session_path), API_ID, API_HASH)
        await asyncio.wait_for(client.connect(), timeout=10)
        
        if not await client.is_user_authorized():
            await client.disconnect()
            return
        
        try:
            chat = await client.get_entity(chat_id)
        except:
            await client.disconnect()
            return
        
        message_count = 0
        flood_counter = 0
        local_stats = {"messages": 0, "stickers": 0, "reports": 0}
        
        # БЕСКОНЕЧНЫЙ ЦИКЛ
        while attack_running:
            try:
                # Адаптивная задержка (если много флуда - замедляемся)
                if flood_counter > 5:
                    await asyncio.sleep(random.uniform(2, 4))
                    flood_counter -= 2
                
                sent = None
                
                # Используем STICKER_CHANCE из переменных окружения
                sticker_chance = STICKER_CHANCE if IS_RAILWAY else 0.5
                
                if random.random() > sticker_chance and sticker_manager.sticker_docs:
                    # Стикер
                    sticker = sticker_manager.get_random_sticker()
                    sent = await client.send_file(chat, sticker)
                    stats['stickers'] += 1
                    local_stats['stickers'] += 1
                    message_count += 1
                    
                    # Сохраняем ссылку на стикер
                    if sent:
                        link_storage.add_link(chat_id, sent.id)
                else:
                    # Текст
                    msg = random.choice(MESSAGES)
                    sent = await client.send_message(chat, msg)
                    stats['messages'] += 1
                    local_stats['messages'] += 1
                    message_count += 1
                
                # Жалоба на каждое N-ое сообщение (из переменных)
                report_every = REPORT_EVERY if IS_RAILWAY else 3
                if message_count % report_every == 0 and sent:
                    try:
                        reason_obj, reason_name = random.choice(REPORT_REASONS)
                        
                        await client(ReportRequest(
                            peer=chat_id,
                            id=[sent.id],
                            reason=reason_obj,
                            message=""
                        ))
                        stats['reports'] += 1
                        local_stats['reports'] += 1
                        print(f"{Colors.YELLOW}🔫 {name}: ЖАЛОБА! ({reason_name}) [{stats['reports']}]{Colors.END}")
                        
                    except Exception as e:
                        print(f"{Colors.RED}❌ {name}: Ошибка жалобы: {e}{Colors.END}")
                        flood_counter += 1
                
                # Задержка из переменных
                delay = ATTACK_DELAY if IS_RAILWAY else random.uniform(0.15, 0.4)
                await asyncio.sleep(delay)
                flood_counter = max(0, flood_counter - 1)
                
            except FloodWaitError as e:
                wait_time = e.seconds
                flood_counter += 3
                print(f"⏳ {name}: ФЛУД! Жду {wait_time} сек [{flood_counter}]")
                await asyncio.sleep(wait_time)
            except Exception as e:
                print(f"⚠️ {name}: {e}")
                flood_counter += 1
                await asyncio.sleep(1)
        
        await client.disconnect()
        
    except asyncio.TimeoutError:
        print(f"❌ {name}: таймаут")
    except Exception as e:
        print(f"❌ {name}: {e}")

# ====================== ЗАПУСК АТАКИ ======================
async def start_attack(sticker_manager, link_storage, email_manager, stats_manager=None, target_link=None):
    """Запуск бесконечной атаки"""
    global attack_running
    
    print(f"\n{Colors.RED}{Colors.BOLD}🔥 ЗАПУСК БЕСКОНЕЧНОЙ АТАКИ 🔥{Colors.END}")
    print("─" * 50)
    
    # Проверяем живые сессии
    alive, dead = await list_sessions()
    
    if not alive:
        print(f"\n{Colors.RED}❌ Нет живых сессий для атаки!{Colors.END}")
        return
    
    # Проверяем наличие стикеров
    if not sticker_manager.sticker_docs:
        print(f"{Colors.YELLOW}⚠️ Стикеры не загружены! Будет только текст.{Colors.END}")
        if IS_RAILWAY:
            print(f"{Colors.CYAN}💡 Попытка автоматической загрузки...{Colors.END}")
            try:
                s_type, s_path, s_name, info = alive[0]
                client = TelegramClient(str(s_path), API_ID, API_HASH)
                await client.connect()
                if await client.is_user_authorized():
                    await sticker_manager.load_stickers_from_pack(client)
                await client.disconnect()
            except Exception as e:
                print(f"{Colors.RED}❌ Ошибка загрузки: {e}{Colors.END}")
    
    chat_id = None
    group_link = None
    
    if target_link:
        # Автоматический режим (для Railway)
        group_link = target_link
        invite_hash = extract_invite_hash(group_link)
        
        print(f"\n{Colors.YELLOW}🔄 Автоматическое вступление в группу...{Colors.END}")
        
        join_tasks = []
        for s_type, s_path, s_name, info in alive:
            join_tasks.append(try_join_group(s_path, invite_hash))
        
        join_results = await asyncio.gather(*join_tasks)
        
        joined = []
        for i, (s_type, s_path, s_name, info) in enumerate(alive):
            success, result = join_results[i]
            if success:
                if isinstance(result, int):
                    chat_id = result
                joined.append((s_type, s_path, s_name, info))
                print(f"{Colors.GREEN}✅ {s_name} - Вступил{Colors.END}")
        
        if not joined:
            print(f"\n{Colors.RED}❌ Нет аккаунтов в группе! Атака невозможна.{Colors.END}")
            return
        
        if not chat_id:
            print(f"{Colors.RED}❌ Не удалось получить ID группы{Colors.END}")
            return
    else:
        # Интерактивный режим (локальный)
        print(f"\n{Colors.CYAN}Варианты входа:{Colors.END}")
        print(f"  1. Ввести ссылку на группу")
        print(f"  2. Ввести ID чата (если уже в группе)")
        
        choice = input(f"{Colors.GREEN}Выбери (1/2): {Colors.END}").strip()
        
        if choice == '2':
            try:
                chat_id = int(input(f"{Colors.GREEN}Введи ID чата: {Colors.END}").strip())
                print(f"{Colors.GREEN}✅ Использую ID: {chat_id}{Colors.END}")
            except:
                print(f"{Colors.RED}❌ Неверный ID{Colors.END}")
                return
        else:
            group_link = input(f"{Colors.GREEN}Введи ссылку на группу: {Colors.END}").strip()
            if not group_link:
                print(f"{Colors.RED}❌ Нужна ссылка!{Colors.END}")
                return
            
            invite_hash = extract_invite_hash(group_link)
            
            # Пытаемся вступить
            print(f"\n{Colors.YELLOW}🔄 Попытка вступления в группу...{Colors.END}")
            
            join_tasks = []
            for s_type, s_path, s_name, info in alive:
                join_tasks.append(try_join_group(s_path, invite_hash))
            
            join_results = await asyncio.gather(*join_tasks)
            
            joined = []
            failed = []
            
            for i, (s_type, s_path, s_name, info) in enumerate(alive):
                success, result = join_results[i]
                if success:
                    if isinstance(result, int):
                        chat_id = result
                    joined.append((s_type, s_path, s_name, info))
                    print(f"{Colors.GREEN}✅ {s_name} - Вступил{Colors.END}")
                else:
                    failed.append((s_type, s_path, s_name, info, result))
                    print(f"{Colors.RED}❌ {s_name} - {result}{Colors.END}")
            
            print(f"\n📊 Вступило: {len(joined)}, Не вступило: {len(failed)}")
            
            if not joined:
                print(f"\n{Colors.RED}❌ Нет аккаунтов в группе! Атака невозможна.{Colors.END}")
                return
            
            if not chat_id:
                print(f"{Colors.RED}❌ Не удалось получить ID группы{Colors.END}")
                return
    
    # Запускаем email жалобы в фоне (если есть ссылки)
    if AUTO_EMAIL_COMPLAINTS and link_storage.links:
        print(f"\n{Colors.CYAN}📧 Запуск EMAIL жалоб в фоне...{Colors.END}")
        links = link_storage.get_random_links(5)
        asyncio.create_task(email_manager.send_all(links))
    elif link_storage.links:
        print(f"{Colors.YELLOW}⚠️ Email жалобы отключены (AUTO_EMAIL_COMPLAINTS=false){Colors.END}")
    else:
        print(f"{Colors.YELLOW}⚠️ Нет сохраненных ссылок для email жалоб{Colors.END}")
    
    # ВКЛЮЧАЕМ ФЛАГ АТАКИ
    attack_running = True
    
    # Обновляем статистику
    if stats_manager:
        stats_manager.increment_starts()
        stats_manager.update(sessions=len(alive), target=group_link or str(chat_id))
    
    # ЗАПУСК АТАКИ
    print(f"\n{Colors.RED}🔥 БЕСКОНЕЧНАЯ АТАКА НАЧАТА с {len(alive)} аккаунтами! Нажми Ctrl+C для остановки{Colors.END}")
    print(f"{Colors.CYAN}📊 Статистика будет обновляться каждые 5 секунд{Colors.END}\n")
    
    stats = {"messages": 0, "stickers": 0, "reports": 0}
    attack_tasks = []
    
    # Запускаем все аккаунты
    for s_type, s_path, s_name, info in alive:
        attack_tasks.append(asyncio.create_task(
            attack_session(s_path, chat_id, stats, s_name, sticker_manager, link_storage)
        ))
    
    # Запускаем периодический вывод статистики
    async def show_stats_periodically():
        last_reports = 0
        last_messages = 0
        last_stickers = 0
        while attack_running:
            await asyncio.sleep(5)
            new_reports = stats['reports'] - last_reports
            new_messages = stats['messages'] - last_messages
            new_stickers = stats['stickers'] - last_stickers
            total_new = new_messages + new_stickers
            
            if total_new > 0:
                speed = total_new / 5  # сообщений в секунду
                print(f"{Colors.YELLOW}📊 Статистика: всего:{stats['messages']+stats['stickers']} "
                      f"(+{total_new}) | ск:{speed:.1f}/с | жалоб:{stats['reports']} (+{new_reports}){Colors.END}")
            
            # Обновляем общую статистику каждую минуту
            if stats_manager and (datetime.now().second % 60 < 5):
                stats_manager.update(
                    messages=stats['messages'] - last_messages,
                    stickers=stats['stickers'] - last_stickers,
                    reports=stats['reports'] - last_reports
                )
            
            last_reports = stats['reports']
            last_messages = stats['messages']
            last_stickers = stats['stickers']
    
    stats_task = asyncio.create_task(show_stats_periodically())
    
    try:
        if MAX_MESSAGES > 0:
            # Ограниченная атака
            total_messages = 0
            while attack_running and total_messages < MAX_MESSAGES:
                await asyncio.sleep(1)
                total_messages = stats['messages'] + stats['stickers']
            attack_running = False
        else:
            # Бесконечная атака
            await asyncio.gather(*attack_tasks)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}🛑 Остановлено пользователем{Colors.END}")
        attack_running = False
    finally:
        attack_running = False
        stats_task.cancel()
    
    # Результаты
    print("\n" + "═" * 50)
    print(f"{Colors.GREEN}📊 ИТОГОВАЯ СТАТИСТИКА:{Colors.END}")
    print(f"  • Сообщений: {stats['messages']}")
    print(f"  • Стикеров: {stats['stickers']}")
    print(f"  {Colors.RED}• КРОСС-ЖАЛОБ: {stats['reports']}{Colors.END}")
    print("═" * 50)
    
    # Обновляем финальную статистику
    if stats_manager:
        stats_manager.update(
            messages=stats['messages'],
            stickers=stats['stickers'],
            reports=stats['reports']
        )
    
    # Показываем сколько ссылок собрано
    print(f"{Colors.CYAN}🔗 Всего собрано ссылок на стикеры: {len(link_storage.links)}{Colors.END}")

# ====================== ПОКАЗАТЬ ССЫЛКИ ======================
async def show_links(link_storage):
    print(f"\n{Colors.CYAN}🔗 СОХРАНЕННЫЕ ССЫЛКИ НА СТИКЕРЫ ({len(link_storage.links)}){Colors.END}")
    print("─" * 60)
    if link_storage.links:
        for i, link in enumerate(link_storage.links[-20:], 1):
            print(f"{Colors.GREEN}{i}.{Colors.END} {link}")
    else:
        print(f"{Colors.YELLOW}Нет сохраненных ссылок{Colors.END}")
    print("─" * 60)

# ====================== УПРАВЛЕНИЕ EMAIL ======================
async def email_menu(email_manager):
    while True:
        clear_screen()
        print_banner()
        print(f"\n{Colors.CYAN}📧 УПРАВЛЕНИЕ EMAIL АККАУНТАМИ{Colors.END}")
        print("─" * 50)
        
        print(f"{Colors.GREEN}1.{Colors.END} Показать все email")
        print(f"{Colors.GREEN}2.{Colors.END} Добавить email")
        print(f"{Colors.GREEN}3.{Colors.END} Удалить email")
        print(f"{Colors.GREEN}4.{Colors.END} Проверить валидность")
        print(f"{Colors.GREEN}5.{Colors.END} Отправить тестовую жалобу")
        print(f"{Colors.GREEN}6.{Colors.END} Назад")
        
        choice = input(f"\n{Colors.GREEN}Выберите: {Colors.END}").strip()
        
        if choice == '1':
            print(f"\n{Colors.CYAN}📧 EMAIL АККАУНТЫ:{Colors.END}")
            for i, acc in enumerate(email_manager.accounts, 1):
                valid = f"{Colors.GREEN}[✓]{Colors.END}" if acc.get('valid') else f"{Colors.RED}[✗]{Colors.END}"
                print(f"{i}. {valid} {acc['email']}")
            input(f"\n{Colors.YELLOW}Нажмите Enter...{Colors.END}")
        
        elif choice == '5':
            await email_manager.test_send()
            input(f"\n{Colors.YELLOW}Нажмите Enter...{Colors.END}")
        
        elif choice == '6':
            break

# ====================== НОВЫЕ ФУНКЦИИ ДЛЯ RAILWAY ======================
async def auto_attack_mode(sticker_manager, link_storage, email_manager, stats_manager):
    """Автоматический режим атаки для Railway"""
    if not AUTO_ATTACK or not TARGET_LINK:
        print(f"{Colors.YELLOW}⚠️ Авто-атака не активирована (AUTO_ATTACK={AUTO_ATTACK}, TARGET_LINK={TARGET_LINK}){Colors.END}")
        return False
    
    print(f"\n{Colors.RED}{Colors.BOLD}🔥 АВТОМАТИЧЕСКАЯ АТАКА НА RAILWAY АКТИВИРОВАНА 🔥{Colors.END}")
    print(f"{Colors.CYAN}🎯 Цель: {TARGET_LINK}{Colors.END}")
    print(f"{Colors.CYAN}⏱️ Задержка: {ATTACK_DELAY} сек{Colors.END}")
    print(f"{Colors.CYAN}📊 Жалоба каждые {REPORT_EVERY} сообщений{Colors.END}")
    print(f"{Colors.CYAN}🎲 Шанс стикера: {STICKER_CHANCE*100}%{Colors.END}")
    
    if MAX_MESSAGES > 0:
        print(f"{Colors.CYAN}📊 Лимит сообщений: {MAX_MESSAGES}{Colors.END}")
    else:
        print(f"{Colors.CYAN}📊 Режим: бесконечный{Colors.END}")
    
    # Запускаем атаку
    await start_attack(sticker_manager, link_storage, email_manager, stats_manager, TARGET_LINK)
    return True

async def railway_health_check():
    """Простой health check для Railway"""
    while True:
        await asyncio.sleep(60)
        session_count = len([f for f in os.listdir(USER_SESSIONS_DIR) if f.endswith('.session')])
        bot_count = len([f for f in os.listdir(BOT_SESSIONS_DIR) if f.endswith('.session')])
        logger.info(f"🟢 Бот работает... Сессий: {session_count}, Ботов: {bot_count}")

async def railway_mode(sticker_manager, link_storage, email_manager, stats_manager):
    """Режим работы на Railway"""
    print(f"\n{Colors.CYAN}🚀 РЕЖИМ RAILWAY АКТИВИРОВАН{Colors.END}")
    print(f"{Colors.GREEN}✅ Бот запущен и готов к работе!{Colors.END}")
    
    session_count = len([f for f in os.listdir(USER_SESSIONS_DIR) if f.endswith('.session')])
    bot_count = len([f for f in os.listdir(BOT_SESSIONS_DIR) if f.endswith('.session')])
    
    print(f"{Colors.CYAN}📁 Сессии: {session_count} файлов{Colors.END}")
    print(f"{Colors.CYAN}🤖 Боты: {bot_count} файлов{Colors.END}")
    
    # Автоматически добавляем ботов
    await auto_add_bots()
    
    # Автоматически загружаем стикеры если нужно
    if AUTO_LOAD_STICKERS and session_count > 0:
        print(f"{Colors.CYAN}🎨 Автоматическая загрузка стикеров...{Colors.END}")
        try:
            # Используем первую живую сессию
            for f in os.listdir(USER_SESSIONS_DIR):
                if f.endswith('.session'):
                    session_path = os.path.join(USER_SESSIONS_DIR, f)
                    client = TelegramClient(str(session_path), API_ID, API_HASH)
                    await client.connect()
                    if await client.is_user_authorized():
                        await sticker_manager.load_stickers_from_pack(client)
                    await client.disconnect()
                    break
        except Exception as e:
            print(f"{Colors.RED}❌ Ошибка загрузки стикеров: {e}{Colors.END}")
    
    # Запускаем health check
    asyncio.create_task(railway_health_check())
    
    # Пытаемся запустить авто-атаку
    if await auto_attack_mode(sticker_manager, link_storage, email_manager, stats_manager):
        return  # Если атака запущена - выходим
    
    # Иначе просто ждем
    print(f"{Colors.YELLOW}⚠️ Авто-атака не запущена. Бот в режиме ожидания...{Colors.END}")
    while True:
        await asyncio.sleep(10)

# ====================== ГЛАВНОЕ МЕНЮ ======================
def clear_screen():
    if not IS_RAILWAY:  # На Railway не очищаем экран
        os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    banner = f"""
{Colors.RED}{Colors.BOLD}╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║     ████████╗███████╗██╗     ███████╗ ██████╗ ██████╗  █████╗║
║     ╚══██╔══╝██╔════╝██║     ██╔════╝██╔════╝ ██╔══██╗██╔══██║
║        ██║   █████╗  ██║     █████╗  ██║  ███╗██████╔╝███████║
║        ██║   ██╔══╝  ██║     ██╔══╝  ██║   ██║██╔══██╗██╔══██║
║        ██║   ███████╗███████╗███████╗╚██████╔╝██║  ██║██║  ██║
║        ╚═╝   ╚══════╝╚══════╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝
║                                                               ║
║     {Colors.CYAN}███████╗██████╗  █████╗ ███╗   ███╗{Colors.RED}                     ║
║     {Colors.CYAN}██╔════╝██╔══██╗██╔══██╗████╗ ████║{Colors.RED}                     ║
║     {Colors.CYAN}███████╗██████╔╝███████║██╔████╔██║{Colors.RED}                     ║
║     {Colors.CYAN}╚════██║██╔══██╗██╔══██║██║╚██╔╝██║{Colors.RED}                     ║
║     {Colors.CYAN}███████║██║  ██║██║  ██║██║ ╚═╝ ██║{Colors.RED}                     ║
║     {Colors.CYAN}╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝{Colors.RED}                     ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝{Colors.END}
"""
    print(banner)
    if IS_RAILWAY:
        print(f"{Colors.YELLOW}⚠️  Railway режим: меню недоступно, бот работает автоматически{Colors.END}")

def print_menu():
    if IS_RAILWAY:
        return
    
    menu = f"""
{Colors.BOLD}{Colors.BLUE}╔════════════════════════════════════════════════════════╗
║                    ГЛАВНОЕ МЕНЮ                         ║
╠════════════════════════════════════════════════════════╣
║                                                        ║
║  {Colors.GREEN}[1]{Colors.END} 📱 Добавить пользовательскую сессию              ║
║  {Colors.GREEN}[2]{Colors.END} 🤖 Добавить бота                               ║
║  {Colors.GREEN}[3]{Colors.END} 📋 Проверить все сессии                        ║
║  {Colors.GREEN}[4]{Colors.END} 🧹 Удалить мертвые сессии                      ║
║  {Colors.GREEN}[5]{Colors.END} 🎨 Загрузить стикеры из пака                   ║
║  {Colors.GREEN}[6]{Colors.END} 🔗 Показать сохраненные ссылки                 ║
║  {Colors.GREEN}[7]{Colors.END} 📧 Управление email аккаунтами                 ║
║  {Colors.GREEN}[8]{Colors.END} 🚀 ЗАПУСТИТЬ БЕСКОНЕЧНУЮ АТАКУ                 ║
║  {Colors.GREEN}[9]{Colors.END} 📊 Показать общую статистику                   ║
║  {Colors.GREEN}[10]{Colors.END} ❌ Выход                                      ║
║                                                        ║
╚════════════════════════════════════════════════════════╝{Colors.END}
"""
    print(menu)

# ====================== ОСНОВНОЙ ЦИКЛ ======================
async def main():
    # Создаем менеджеры
    sticker_manager = StickerManager()
    link_storage = StickerLinkStorage()
    email_manager = EmailManager()
    stats_manager = StatsManager()
    
    if IS_RAILWAY:
        # На Railway запускаем специальный режим
        await railway_mode(sticker_manager, link_storage, email_manager, stats_manager)
        return
    
    # Локальный режим - обычное меню
    while True:
        clear_screen()
        print_banner()
        print_menu()
        
        choice = input(f"{Colors.GREEN}Выберите действие (1-10): {Colors.END}").strip()
        
        if choice == '1':
            await add_user_session()
            input(f"\n{Colors.YELLOW}Нажмите Enter для продолжения...{Colors.END}")
            
        elif choice == '2':
            await add_bot_session()
            input(f"\n{Colors.YELLOW}Нажмите Enter для продолжения...{Colors.END}")
            
        elif choice == '3':
            await list_sessions()
            input(f"\n{Colors.YELLOW}Нажмите Enter для продолжения...{Colors.END}")
            
        elif choice == '4':
            await clean_dead_sessions()
            input(f"\n{Colors.YELLOW}Нажмите Enter для продолжения...{Colors.END}")
            
        elif choice == '5':
            await load_stickers_menu(sticker_manager)
            input(f"\n{Colors.YELLOW}Нажмите Enter для продолжения...{Colors.END}")
            
        elif choice == '6':
            await show_links(link_storage)
            input(f"\n{Colors.YELLOW}Нажмите Enter для продолжения...{Colors.END}")
            
        elif choice == '7':
            await email_menu(email_manager)
            
        elif choice == '8':
            await start_attack(sticker_manager, link_storage, email_manager, stats_manager)
            input(f"\n{Colors.YELLOW}Нажмите Enter для продолжения...{Colors.END}")
            
        elif choice == '9':
            stats_manager.print_stats()
            input(f"\n{Colors.YELLOW}Нажмите Enter для продолжения...{Colors.END}")
            
        elif choice == '10':
            print(f"\n{Colors.YELLOW}👋 До свидания, создатель!{Colors.END}")
            break
            
        else:
            print(f"{Colors.RED}❌ Неверный выбор!{Colors.END}")
            time.sleep(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}👋 Пока!{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}❌ Ошибка: {e}{Colors.END}")
        import traceback
        traceback.print_exc()
