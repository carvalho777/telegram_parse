import argparse
import asyncio
import csv
import os
import sys
from collections import defaultdict

# Fix для Python 3.10+ на Windows - создаем event loop ДО импорта Telethon
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.set_event_loop(asyncio.new_event_loop())

from dotenv import load_dotenv
from openpyxl import Workbook
from telethon import TelegramClient

# Загружаем переменные из .env файла
load_dotenv()

# ========== НАСТРОЙКИ ==========
# Список групп/каналов для парсинга
GROUPS = [
	"@AutoTradeRussia",
]
# ==============================


def save_to_xlsx(csv_file: str, xlsx_file: str):
	"""Сохраняет данные из CSV в формат XLSX"""
	try:
		wb = Workbook()
		ws = wb.active
		ws.title = 'Участники'

		# Читаем CSV и пишем в XLSX
		with open(csv_file, 'r', encoding='utf-8-sig') as f:
			reader = csv.reader(f)
			for row_idx, row in enumerate(reader, 1):
				for col_idx, value in enumerate(row, 1):
					ws.cell(row=row_idx, column=col_idx, value=value)

		# Автоматическое выравнивание ширины столбцов
		for column in ws.columns:
			max_length = 0
			column_letter = column[0].column_letter
			for cell in column:
				if len(str(cell.value or '')) > max_length:
					max_length = len(str(cell.value or ''))
			ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

		wb.save(xlsx_file)
		print(f'✓ Сохранено в {xlsx_file}')
	except Exception as e:
		print(f'⚠ Ошибка при сохранении XLSX: {e}')


# ==============================


async def gather_users(api_id: int, api_hash: str, session: str, phone: str, group: str, limit: int | None, out: str):
	client = TelegramClient(session, api_id, api_hash)
	await client.start(phone=phone)

	try:
		target = await client.get_entity(group)
	except Exception as e:
		print(f"Не удалось получить группу/чат '{group}': {e}")
		await client.disconnect()
		return

	counts = defaultdict(int)
	users = {}

	print('Сканирую сообщения, это может занять время...')
	async for msg in client.iter_messages(target, limit=limit):
		sid = msg.sender_id
		if not sid:
			continue
		counts[sid] += 1
		if sid not in users:
			try:
				sender = await msg.get_sender()
				users[sid] = {
					'id': sid,
					'access_hash': getattr(sender, 'access_hash', None),
					'username': getattr(sender, 'username', None),
					'first_name': getattr(sender, 'first_name', None),
					'last_name': getattr(sender, 'last_name', None),
					'is_bot': getattr(sender, 'bot', False),
				}
			except Exception:
				users[sid] = {
					'id': sid,
					'username': None,
					'first_name': None,
					'last_name': None,
					'is_bot': False,
				}

	# Write CSV
	fieldnames = ['user_id', 'access_hash', 'username', 'first_name', 'last_name', 'is_bot', 'message_count']
	with open(out, 'w', newline='', encoding='utf-8-sig') as f:
		writer = csv.DictWriter(f, fieldnames=fieldnames)
		writer.writeheader()
		for sid, cnt in sorted(counts.items(), key=lambda kv: kv[1], reverse=True):
			u = users.get(sid, {})
			writer.writerow({
				'user_id': sid,
				'access_hash': u.get('access_hash'),
				'username': u.get('username'),
				'first_name': u.get('first_name'),
				'last_name': u.get('last_name'),
				'is_bot': u.get('is_bot', False),
				'message_count': cnt,
			})

	print(f'Готово. Сохранено {len(counts)} пользователей в {out}')
	
	# Сохраняем также в XLSX
	xlsx_file = out.replace('.csv', '.xlsx')
	save_to_xlsx(out, xlsx_file)
	
	await client.disconnect()


def parse_args():
	p = argparse.ArgumentParser(description='Парсер авторов сообщений из телеграм-группы')
	p.add_argument('--api-id', type=int, default=os.environ.get('TELEGRAM_API_ID'), help='API ID (или TELEGRAM_API_ID)')
	p.add_argument('--api-hash', type=str, default=os.environ.get('TELEGRAM_API_HASH'), help='API HASH (или TELEGRAM_API_HASH)')
	p.add_argument('--phone', type=str, default=os.environ.get('TELEGRAM_PHONE'), help='Номер телефона Telegram (или TELEGRAM_PHONE)')
	p.add_argument('--session', type=str, default='session', help='Имя файла сессии (по умолчанию "session")')
	p.add_argument('--limit', type=int, default=None, help='Сколько последних сообщений просканировать (по умолчанию все)')
	p.add_argument('--out-dir', type=str, default='.', help='Директория для сохранения CSV файлов (по умолчанию текущая)')
	return p.parse_args()


async def process_groups(api_id: int, api_hash: str, session: str, phone: str, groups: list, limit: int | None, out_dir: str):
	"""Обрабатывает список групп"""
	for group in groups:
		group_name = group.replace('@', '').replace('/', '_')
		out_file = os.path.join(out_dir, f'{group_name}_participants.csv')
		print(f'\n--- Обработка группы: {group} ---')
		await gather_users(api_id, api_hash, session, phone, group, limit, out_file)


def main():
	if not GROUPS:
		print('Ошибка: список GROUPS в начале файла пуст!')
		return

	args = parse_args()
	if not args.api_id or not args.api_hash or not args.phone:
		print('Требуется указать --api-id, --api-hash и --phone или задать TELEGRAM_API_ID, TELEGRAM_API_HASH и TELEGRAM_PHONE в окружении')
		return

	# Создаём директорию для результатов, если её нет
	if args.out_dir != '.' and not os.path.exists(args.out_dir):
		os.makedirs(args.out_dir)

	try:
		asyncio.run(process_groups(int(args.api_id), args.api_hash, args.session, args.phone, GROUPS, args.limit, args.out_dir))
		print('\n✅ Все группы обработаны')
	except KeyboardInterrupt:
		print('\nОперация прервана пользователем')


if __name__ == '__main__':
	main()

