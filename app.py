from flask import Flask, request, jsonify
from playwright.sync_api import sync_playwright
import json
import os
from dotenv import load_dotenv
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import re

load_dotenv()

app = Flask(__name__)
GOOGLE_MAPS_URL = os.getenv('GOOGLE_MAPS_URL')





def scrape_google_maps(search_text):
    results = {
        'search_text': search_text,
        'businesses': [],
        'error': None
    }
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            print(f"[*] Navigating to Google Maps...")
            page.goto(GOOGLE_MAPS_URL, wait_until='domcontentloaded')
            
            print("[*] Waiting for search input...")
            page.wait_for_selector('input[role="combobox"]', timeout=10000)
            
            combobox = page.query_selector('input[role="combobox"]')
            if combobox:
                print(f"[*] Entering search text: '{search_text}'")
                combobox.fill(search_text)
                
                combobox.press('Enter')
                print("[*] Waiting for page to load after search...")
                
                page.wait_for_load_state('networkidle')
                page.wait_for_timeout(2000)
                
                print("[*] Page loaded. Scrolling to load more results...")
            
            selectors = [
                'div[aria-label*="results"]',
                'div[aria-label*="Results"]',
                '[role="main"] [role="region"]',
                'div[role="region"]',
                '[role="feed"]',
                'div.m6QErb'
            ]
            
            results_panel = None
            for selector in selectors:
                panel = page.query_selector(selector)
                if panel:
                    results_panel = panel
                    print(f"[*] Found results panel with selector: {selector}")
                    break
            
            if results_panel:
                for scroll_num in range(10):
                    print(f"[*] Scroll #{scroll_num + 1}...")
                    page.evaluate('''(el) => {
                        el.scrollTop = el.scrollHeight;
                    }''', results_panel)
                    page.wait_for_timeout(1500)
            else:
                print("[!] Results panel not found, trying document scroll...")
                for scroll_num in range(10):
                    print(f"[*] Scroll #{scroll_num + 1}...")
                    page.evaluate('window.scrollBy(0, 500)')
                    page.wait_for_timeout(1500)
            
            print("[*] Scraping businesses...")
            # Find all fontBodyMedium divs
            body_medium_elements = page.query_selector_all('.fontBodyMedium')
            
            for body_medium in body_medium_elements:
                try:
                    # Find fontHeadlineSmall inside fontBodyMedium (business name)
                    headline = body_medium.query_selector('.fontHeadlineSmall')
                    business_name = headline.text_content().strip() if headline else None
                    
                    if not business_name:
                        continue
                    
                    # Find UsdlK inside fontBodyMedium (phone number)
                    phone_elem = body_medium.query_selector('.UsdlK')
                    if not phone_elem:
                        continue

                    print(phone_elem.text_content(),business_name)

                    phone_number = phone_elem.text_content().strip() if phone_elem else "0"
                    
                    results['businesses'].append({
                        'business_name': business_name,
                        'phone_number': phone_number
                    })
                except Exception as e:
                    print(f"[!] Error processing business element: {e}")
            
            print(f"\n[+] Found {len(results['businesses'])} businesses")
            
            browser.close()
            
    except Exception as e:
        results['error'] = str(e)
        print(f"[!] Error during scraping: {e}")
    
    return results


def create_excel_file(businesses, search_text):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Results"
    
    headers = ['Business Name', 'Phone Number']
    ws.append(headers)
    
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    for business in businesses:
        ws.append([
            business['business_name'],
            business['phone_number']
        ])
    
    ws.column_dimensions['A'].width = 40
    ws.column_dimensions['B'].width = 20
    
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    
    output_file = f"results_{search_text.replace(' ', '_')}.xlsx"
    wb.save(output_file)
    return output_file


@app.route('/scrape', methods=['POST'])
def scrape():
    data = request.get_json()
    
    if not data or 'search_text' not in data:
        return jsonify({'error': 'Missing search_text in request body'}), 400
    
    search_text = data['search_text']
    raw_results = scrape_google_maps(search_text)
    excel_file = create_excel_file(raw_results['businesses'], search_text)
    
    return jsonify({
        'status': 'success',
        'search_text': search_text,
        'businesses': raw_results['businesses'],
        'total_records': len(raw_results['businesses']),
        'excel_file': excel_file,
        'error': raw_results['error']
    })


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
