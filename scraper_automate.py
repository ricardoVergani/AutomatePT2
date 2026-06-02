import time
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
 
TERMO_BUSCA = "Montilla Rum"
MAX_PAGINAS = 3
 
 
def criar_driver():
    options = Options()
    options.add_argument("--start-maximized")
    return webdriver.Chrome(options=options)
 
 
def buscar_produto(driver, termo):
    driver.get("https://www.mercadolivre.com.br")
    time.sleep(2)
    campo = WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR,
            "input.nav-search-input, input[placeholder*='Buscar'], input[type='text']"))
    )
    campo.send_keys(termo, Keys.ENTER)
    time.sleep(3)
 
 
def rolar_pagina(driver):
    for _ in range(5):
        driver.execute_script("window.scrollBy(0, 800)")
        time.sleep(0.4)
 
 
def extrair_produtos_pagina(driver):
    rolar_pagina(driver)
    cards = (driver.find_elements(By.CSS_SELECTOR, "li.ui-search-layout__item")
          or driver.find_elements(By.CSS_SELECTOR, "div.poly-card"))
    produtos = []
 
    for card in cards:
        titulo = ""
        for sel in [".poly-component__title", "h2.ui-search-item__title", "h2", "a[title]"]:
            try:
                el = card.find_element(By.CSS_SELECTOR, sel)
                titulo = el.get_attribute("title") or el.text
                if titulo: break
            except: continue
 
        try:
            inteiro = card.find_element(By.CSS_SELECTOR, ".andes-money-amount__fraction").text
            try:    preco = f"R$ {inteiro},{card.find_element(By.CSS_SELECTOR, '.andes-money-amount__cents').text}"
            except: preco = f"R$ {inteiro}"
        except: preco = "N/D"
 
        link = "N/D"
        for sel in ["a.poly-component__title", "a.ui-search-link", "a"]:
            try:
                link = card.find_element(By.CSS_SELECTOR, sel).get_attribute("href") or "N/D"
                if link != "N/D": break
            except: continue
 
        if titulo:
            produtos.append({"titulo": titulo, "preco": preco, "link": link})
 
    return produtos
 
 
def proxima_pagina(driver):
    for sel in ["a.andes-pagination__link--next", "li.andes-pagination__button--next a",
                "[class*='pagination__button--next'] a"]:
        try:
            driver.execute_script("arguments[0].click();", driver.find_element(By.CSS_SELECTOR, sel))
            time.sleep(3)
            return True
        except: continue
    return False
 
 
def coletar_todos(driver):
    todos = []
    for pagina in range(1, MAX_PAGINAS + 1):
        todos.extend(extrair_produtos_pagina(driver))
        print(f"Pagina {pagina}: {len(todos)} coletados")
        if pagina < MAX_PAGINAS and not proxima_pagina(driver):
            break
    return todos
 
 
def filtro_rum(produtos):
    return [p for p in produtos if "rum" in p["titulo"].lower()]
 
 
def filtro_carta_ouro(produtos):
    return [p for p in produtos if "carta" in p["titulo"].lower() and "ouro" in p["titulo"].lower()]
 
 
def exibir(produtos, rotulo):
    print(f"\n{rotulo} [{len(produtos)} resultado(s)]")
    for i, p in enumerate(produtos, 1):
        print(f"  [{i:02d}] {p['titulo']} | {p['preco']}")
        print(f"        {p['link']}")
 
 
def salvar_xlsx(produtos, nome):
    wb = Workbook()
    ws = wb.active
    ws.append(["preco", "nome", "link"])
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF", name="Arial")
        cell.fill = PatternFill("solid", start_color="2D6A4F")
        cell.alignment = Alignment(horizontal="center")
    for p in produtos:
        ws.append([p["preco"], p["titulo"], p["link"]])
    ws.column_dimensions["A"].width = 15
    ws.column_dimensions["B"].width = 55
    ws.column_dimensions["C"].width = 60
    wb.save(f"{nome}.xlsx")
 
 
def main():
    driver = criar_driver()
    buscar_produto(driver, TERMO_BUSCA)
    todos = coletar_todos(driver)
    driver.quit()
 
    rum        = filtro_rum(todos)
    carta_ouro = filtro_carta_ouro(rum)
 
    salvar_xlsx(todos,       "todos")
    salvar_xlsx(rum,         "filtro_rum")
    salvar_xlsx(carta_ouro,  "filtro_carta_ouro")
 
    exibir(todos,       "TODOS")
    exibir(rum,         "FILTRO 1 - RUM")
    exibir(carta_ouro,  "FILTRO 2 - CARTA OURO")
 
 
if __name__ == "__main__":
    main()