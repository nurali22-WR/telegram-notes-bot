from datetime import datetime
from telebot import types
from dotenv import load_dotenv

import telebot
import json
import os

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(text='❓ Помощь', callback_data='help'))
    bot.send_message(message.chat.id, 'Привет! Я бот для заметок.', reply_markup=markup)

def show_help(chat_id):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(text='➕ Добавить заметку', callback_data='add'))
    markup.add(types.InlineKeyboardButton(text='📋 Список заметок', callback_data='list'))
    markup.add(types.InlineKeyboardButton(text='🗑️ Удалить заметку', callback_data='delete'))
    markup.add(types.InlineKeyboardButton(text='✏️ Изменить заметку', callback_data='edit'))
    markup.add(types.InlineKeyboardButton(text='🔍 Найти заметку', callback_data='search'))
    markup.add(types.InlineKeyboardButton(text='❓ Помощь', callback_data='help'))
    bot.send_message(chat_id, 'Список команд:', reply_markup=markup)

@bot.message_handler(commands=['help'])
def message_help(message):
    show_help(message.chat.id)

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == 'help':
        show_help(call.message.chat.id)
        bot.answer_callback_query(
            call.id,
            text="Список команд открыт!"
        )
    elif call.data == 'add':
        bot.send_message(call.message.chat.id, 'Введите текст заметки:')
        bot.register_next_step_handler(call.message, save_note)
    elif call.data == 'list':
        show_list(call.message.chat.id, call.from_user.id)
        bot.answer_callback_query(
            call.id,
            text="Список заметок открыт!"
        )
    elif call.data == 'delete':
        bot.send_message(call.message.chat.id, 'Введите номер заметки для удаления:')
        bot.register_next_step_handler(call.message, remove_note)
    elif call.data == 'edit':
        bot.send_message(call.message.chat.id, 'Введите ID заметки для редактирования:')
        bot.register_next_step_handler(call.message, edit_id)
    elif call.data == 'search':
        bot.send_message(call.message.chat.id, 'Напишите слово для поиска заметки:')
        bot.register_next_step_handler(call.message, search_note)

'==============================================================================================='

@bot.message_handler(commands=['add'])
def add_note(message):
    bot.send_message(message.chat.id, 'Введите текст заметки:')
    bot.register_next_step_handler(message, save_note)

note = {}

def save_note(message):
    if os.path.exists('notes.json'):
        with open('notes.json', 'r', encoding='utf-8') as f:
            notes = json.load(f)
            if not notes:
                notes = []
    else:
        notes = []

    if notes == []:
        note['id'] = 1
    else:
        note['id'] = notes[-1]['id'] + 1
    note['text'] = message.text
    note['user_id'] = message.from_user.id
    note['created_at'] = datetime.now().strftime("%d.%m.%Y %H:%M")

    notes.append(note)

    with open('notes.json', 'w', encoding='utf-8') as f:
        json.dump(notes, f, indent=4, ensure_ascii=False)

    bot.send_message(message.chat.id, 'Заметка сохранена! Чтобы посмотреть все заметки, используйте команду /list')

'==============================================================================================='

@bot.message_handler(commands=['list'])
def show(message):
    show_list(message.chat.id, message.from_user.id)

def show_list(chat_id, user_id):
    if os.path.exists('notes.json'):
        with open('notes.json', 'r', encoding='utf-8') as f:
            notes = json.load(f)
            if not notes:
                bot.send_message(chat_id, 'У вас нет заметок.')
                return
    else:
        bot.send_message(chat_id, 'У вас нет заметок.')
        return
    
    notes_list = []
    for note in notes:
        if user_id == note['user_id']:
            notes_list.append(f"──────────────────\n"
                        f"📝 Заметка №{note['id']}\n\n"
                        f"{note['text']}\n\n"
                        f"🕒 {note['created_at']}\n")
    if notes_list:
        bot.send_message(chat_id, 'Ваши заметки:\n' + '\n'.join(notes_list) + '\nДополнительно /help')
    else:
        bot.send_message(chat_id, 'У вас нет заметок.')

'==============================================================================================='

@bot.message_handler(commands=['delete'])
def delete_note(message):
    bot.send_message(message.chat.id, 'Введите номер заметки для удаления:')
    bot.register_next_step_handler(message, remove_note)

def remove_note(message):
    try:
        number = int(message.text)
    except ValueError:
        bot.send_message(message.chat.id, 'Введите числовой ID заметки.')
        return

    if os.path.exists('notes.json'):
        with open('notes.json', 'r', encoding='utf-8') as f:
            notes = json.load(f)
            if not notes:
                bot.send_message(message.chat.id, 'У вас нет заметок.')
                return
    else:
        bot.send_message(message.chat.id, 'У вас нет заметок.')
        return
    
    id_list = []
    for note in notes:
        id_list.append(note['id'])
    if number not in id_list:
        bot.send_message(message.chat.id, 'Заметка не найдена.')
        return

    changed_notes = []

    for note in notes:
        if number == note['id'] and message.from_user.id == note['user_id']:
            continue
        else:
            changed_notes.append(note)

    with open('notes.json', 'w', encoding='utf-8') as f:
        json.dump(changed_notes, f, indent=4, ensure_ascii=False)

    bot.send_message(message.chat.id, 'Ваша заметка удалена! Дополнительно /help')

'==============================================================================================='

@bot.message_handler(commands=['edit'])
def edit(message):
    bot.send_message(message.chat.id, 'Введите ID заметки для редактирования:')
    bot.register_next_step_handler(message, edit_id)

def edit_id(message):
    note_id = int(message.text)
    bot.send_message(message.chat.id, 'Введите текст:')
    bot.register_next_step_handler(message, change_note, note_id)

def change_note(message, note_id):
    if os.path.exists('notes.json'):
        with open('notes.json', 'r', encoding='utf-8') as f:
            notes = json.load(f)
            if not notes:
                notes = []
    else:
        notes = []
    
    for note in notes:
        if note_id == note['id']:
            note['text'] = message.text

    with open('notes.json', 'w', encoding='utf-8') as f:
        json.dump(notes, f, indent=4, ensure_ascii=False)

    bot.send_message(message.chat.id, 'Заметка редактирована! Чтобы посмотреть все заметки, используйте команду /list')
    
'==============================================================================================='

@bot.message_handler(commands=['search'])
def search(message):
    bot.send_message(message.chat.id, 'Напишите слово для поиска заметки:')
    bot.register_next_step_handler(message, search_note)

def search_note(message):
    key_word = message.text.lower()

    if os.path.exists('notes.json'):
        with open('notes.json', 'r', encoding='utf-8') as f:
            notes = json.load(f)
            if not notes:
                bot.send_message(message.chat.id, 'У вас нет заметок.')
                return
    else:
        bot.send_message(message.chat.id, 'У вас нет заметок.')
        return
    
    found_notes = []

    for note in notes:
        word_list = note['text'].split()
        for w in word_list:
            if key_word == w.lower():
                found_notes.append(note)

    list = []
    for note in found_notes:
        if message.from_user.id == note['user_id']:
            list.append(f"──────────────────\n"
                        f"📝 Заметка №{note['id']}\n\n"
                        f"{note['text']}\n\n"
                        f"🕒 {note['created_at']}\n")
    if list:
        bot.send_message(message.chat.id, 'Ваши заметки:\n' + '\n'.join(list) + '\nДополнительно /help')
    else:
        bot.send_message(message.chat.id, 'Заметка не найдена.')
    



bot.polling(none_stop=True)