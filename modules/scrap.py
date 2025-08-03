from .models import db, BettingOpportunity
import asyncio
from dataclasses import dataclass
from typing import List
from datetime import datetime
from playwright.async_api import async_playwright
from flask import Flask
from flask import request
import time
# Data class for BetEntry
@dataclass
class BetEntry:
    profit: str
    age: str
    bookmakers: List[str]
    sports: List[str]
    times: List[str]
    events: List[str]
    event_links: List[str]
    leagues: List[str]
    markets: List[str]
    odds: List[str]
    stake_limits: List[str]

# Function to store the bet in the database
def store_bet_in_database(bet: BetEntry, app) -> bool:
    with app.app_context():
        try:
            formatted_times = []
            for time_str in bet.times:
                formatted_time = time_str[:5] + ' ' + time_str[5:]
                formatted_times.append(formatted_time)
            
            profit_value = float(bet.profit.replace('%', '').replace(',', '.'))
            
            bet_data = {
                'profit': profit_value,
                'age': bet.age,
                'created_at': datetime.now()
            }
            
            for i in range(4):
                if i < len(bet.bookmakers):
                    odds_value = float(bet.odds[i].split()[0]) if bet.odds[i] else 0.0
                    bet_data.update({
                        f'bookmaker{i+1}': bet.bookmakers[i],
                        f'sport{i+1}': bet.sports[i],
                        f'time{i+1}': formatted_times[i],
                        f'event{i+1}': bet.events[i],
                        f'event_link{i+1}': bet.event_links[i],
                        f'league{i+1}': bet.leagues[i],
                        f'market{i+1}': bet.markets[i],
                        f'odds{i+1}': odds_value,
                        f'stake_limit{i+1}': bet.stake_limits[i]
                    })
                else:
                    bet_data.update({
                        f'bookmaker{i+1}': None,
                        f'sport{i+1}': None,
                        f'time{i+1}': None,
                        f'event{i+1}': None,
                        f'event_link{i+1}': None,
                        f'league{i+1}': None,
                        f'market{i+1}': None,
                        f'odds{i+1}': None,
                        f'stake_limit{i+1}': None
                    })
            
            stored_bet = BettingOpportunity.add_or_update(bet_data)
            return True
            
        except Exception as e:
            print(f"Error storing bet: {str(e)}")
            return False

# Function to get the table data using Playwright
async def get_table_data_from_page(page) -> List[BetEntry]:
    print("Getting table data...")
    bet_entries = []
    base_url = "https://pt.surebet.com"
    # Recarrega a página de surebets
    await page.goto("https://pt.surebet.com/surebets")
    await page.wait_for_selector('tbody.surebet_record')

    html = await page.content()
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')
    table = soup.find('table', id='surebets-table')
    if not table:
        print("Table not found!")
        return []
    rows = table.find_all('tr')
    current_bet = None
    bookmakers = []
    sports = []
    times = []
    events = []
    event_links = []
    leagues = []
    markets = []
    odds_list = []
    stake_limits = []
    for row in rows:
        if row.find('th'):
            continue
        profit_span = row.find('span', class_='profit')
        if profit_span:
            if current_bet:
                bet_entry = BetEntry(
                    profit=current_bet['profit'],
                    age=current_bet['age'],
                    bookmakers=bookmakers,
                    sports=sports,
                    times=times,
                    events=events,
                    event_links=event_links,
                    leagues=leagues,
                    markets=markets,
                    odds=odds_list,
                    stake_limits=stake_limits
                )
                bet_entries.append(bet_entry)
            current_bet = {
                'profit': profit_span.text.strip(),
                'age': row.find('span', class_='age').text.strip()
            }
            bookmakers = []
            sports = []
            times = []
            events = []
            event_links = []
            leagues = []
            markets = []
            odds_list = []
            stake_limits = []
        bookmaker_cell = row.find('td', class_='booker')
        if bookmaker_cell:
            if bookmaker_cell.find('a'):
                bookmakers.append(bookmaker_cell.find('a').text.strip())
            sport_span = bookmaker_cell.find('span', class_='minor')
            if sport_span:
                sports.append(sport_span.text.strip())
        time_cell = row.find('td', class_='time')
        if time_cell and time_cell.find('abbr'):
            times.append(time_cell.find('abbr').text.strip())
        event_cell = row.find('td', class_='event')
        if event_cell:
            event_link = event_cell.find('a')
            if event_link:
                events.append(event_link.text.strip())
                relative_path = event_link.get('href', '')
                full_url = base_url + relative_path if relative_path else ''
                event_links.append(full_url)
            else:
                events.append('')
                event_links.append('')
            leagues.append(event_cell.find('span', class_='minor').text.strip() if event_cell.find('span', class_='minor') else '')
        market_cell = row.find('td', class_='coeff')
        if market_cell and market_cell.find('abbr'):
            markets.append(market_cell.find('abbr').text.strip())
        odds_cell = row.find('td', class_='value')
        if odds_cell:
            odds_value = odds_cell.find('a', class_='value_link')
            odds_list.append(odds_value.text.strip() if odds_value else '')
            stake_limit = odds_cell.find('span', class_='limit')
            stake_limits.append(stake_limit.text.strip() if stake_limit else '')
    if current_bet:
        bet_entry = BetEntry(
            profit=current_bet['profit'],
            age=current_bet['age'],
            bookmakers=bookmakers,
            sports=sports,
            times=times,
            events=events,
            event_links=event_links,
            leagues=leagues,
            markets=markets,
            odds=odds_list,
            stake_limits=stake_limits
        )
        bet_entries.append(bet_entry)
    return bet_entries

# Function to start scraping in a loop
async def start_scraping(app):
    async with async_playwright() as p:
        browser = await p.chromium.launch(slow_mo=300)
        page = await browser.new_page()
        max_attempts = 3
        for attempt in range(1, max_attempts + 1):
            print(f"Tentativa de login {attempt}/{max_attempts}")
            await page.goto("https://pt.surebet.com/users/sign_in")
            await page.type('input[name="user[email]"]', 'matheussurebet@outlook.com', delay=100)
            time.sleep(4)
            await page.type('input[name="user[password]"]', 'senhanova123', delay=100)
            time.sleep(7)
            await page.click('input[name="commit"]')
            time.sleep(3)
            current_url = page.url
            print("URL após login:", current_url)
            if "/plan/buy" not in current_url:
                break
            elif attempt == max_attempts:
                raise Exception("Acesso negado: Redirecionado para página de compra após múltiplas tentativas. Verifique o login ou a assinatura.")
            else:
                print("Redirecionado para página de compra, tentando novamente...")
        # Após login bem-sucedido

        await page.wait_for_url("**/surebets", timeout=10000)
        # Loop de scraping mantendo a sessão
        while True:
            try:
                with app.app_context():
                    bets = await get_table_data_from_page(page)
                    for bet in bets:
                        store_bet_in_database(bet, app)
                await asyncio.sleep(60)
            except Exception as e:
                print(f"Error in scraping loop: {str(e)}")
                await asyncio.sleep(60)
        await browser.close()