import time
import csv
import pyperclip
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ==========================================
# 사용자 설정 (또는 실행 시 입력)
# ==========================================
NAVER_ID = "" 
NAVER_PW = ""
SEARCH_KEYWORD = ""

def setup_driver():
    """셀레니움 웹 드라이버 설정"""
    options = webdriver.ChromeOptions()
    options.add_experimental_option("detach", True) 
    options.add_argument("--log-level=3")
    # 창 최대화 (요소가 잘 보이도록)
    options.add_argument("--start-maximized")
    
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)
    return driver

def login_naver(driver, user_id, user_pw):
    """네이버 로그인 (Pyperclip 이용해 캡차 우회)"""
    print("네이버 로그인 페이지로 이동합니다...")
    driver.get("https://nid.naver.com/nidlogin.login")
    time.sleep(2)

    try:
        # 아이디 입력
        id_input = driver.find_element(By.ID, "id")
        id_input.click()
        pyperclip.copy(user_id)
        actions = ActionChains(driver)
        actions.key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
        time.sleep(1)

        # 비밀번호 입력
        pw_input = driver.find_element(By.ID, "pw")
        pw_input.click()
        pyperclip.copy(user_pw)
        actions = ActionChains(driver)
        actions.key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
        time.sleep(1)

        # 로그인 버튼 클릭
        driver.find_element(By.ID, "log.login").click()
        print("로그인 시도 완료. 2차 인증이나 캡차가 뜰 경우 수동으로 해결할 시간을 줍니다.")
        time.sleep(5) 
    except Exception as e:
        print(f"로그인 중 오류 발생: {e}")

def collect_brand_connect_products(driver, keyword, target_count=30):
    """브랜드 커넥트 접속 및 상품명 수집 (업데이트된 선택자 적용)"""
    print(f"브랜드 커넥트로 이동하여 '{keyword}' 검색을 시작합니다...")
    
    driver.get("https://brandconnect.naver.com/") 
    time.sleep(3)

    # [추가됨] 팝업 닫기 ("7일 보지 않기")
    try:
        # 제공해주신 클래스: BannerPopup_btn_no_see__JRrR4
        popup_selector = "button.BannerPopup_btn_no_see__JRrR4"
        
        # 팝업이 뜰 때까지 최대 5초 대기 (없으면 넘어감)
        wait_popup = WebDriverWait(driver, 5)
        close_btn = wait_popup.until(EC.element_to_be_clickable((By.CSS_SELECTOR, popup_selector)))
        close_btn.click()
        print("팝업('7일 보지 않기')을 닫았습니다.")
        time.sleep(1)
    except Exception:
        # 팝업이 없거나 타임아웃 되면 무시하고 진행
        print("팝업이 없거나 자동으로 닫혔습니다.")

    try:
        # [수정됨] 제공해주신 클래스명으로 검색창 찾기
        # 클래스: TextInput_input__LGA4i TextInput_is_only_input__2QkVt
        # 공백이 있는 클래스는 '.'으로 연결하거나 일부만 사용
        search_selector = "input.TextInput_input__LGA4i"
        
        # 검색창이 로드될 때까지 대기
        wait = WebDriverWait(driver, 15)
        search_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, search_selector)))
        
        search_input.click()
        time.sleep(0.5)
        search_input.clear()
        search_input.send_keys(keyword)
        search_input.send_keys(Keys.ENTER)
        print("검색어 입력 후 엔터.")
        time.sleep(3)
        
    except Exception as e:
        print(f"검색창을 찾는데 실패했습니다. (오류: {e})")
        print("수동으로 검색을 진행해주세요.")
        time.sleep(10)

    print("상품 정보를 수집합니다...")
    collected_data = []
    
    # [수정됨] 제공해주신 클래스명으로 상품명 찾기
    product_name_selector = "span.ProductItem_ell__9YeTU"
    
    body = driver.find_element(By.TAG_NAME, "body")
    
    # 데이터를 충분히 모을 때까지 반복
    start_time = time.time()
    while len(collected_data) < target_count:
        # 타임아웃 방지 (2분)
        if time.time() - start_time > 120:
            print("시간 초과로 수집을 중단합니다.")
            break

        # 현재 화면의 상품명 요소들 찾기
        product_elements = driver.find_elements(By.CSS_SELECTOR, product_name_selector)
        
        if not product_elements:
            print("상품을 찾지 못했습니다. 로딩 중이거나 선택자가 변경되었을 수 있습니다.")
            time.sleep(2)
        
        current_len = len(collected_data)
        
        for el in product_elements:
            try:
                name = el.text.strip()
                # 빈 문자열이 아니고, 중복이 아니면 추가
                if name and name not in collected_data:
                    collected_data.append(name)
                    print(f"수집됨 [{len(collected_data)}/{target_count}]: {name}")
                    
                    if len(collected_data) >= target_count:
                        break
            except:
                continue
        
        if len(collected_data) >= target_count:
            break
            
        # 스크롤 다운
        body.send_keys(Keys.PAGE_DOWN)
        time.sleep(1) # 로딩 대기
        
        # 스크롤 후 데이터가 늘지 않았다면 끝까지 갔거나 로딩이 느린 것
        if len(collected_data) == current_len:
            time.sleep(1)

    print(f"총 {len(collected_data)}개의 상품명을 수집했습니다.")
    return collected_data

def save_to_csv(data, filename="products.csv"):
    """CSV 파일 저장"""
    try:
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(["번호", "상품명"]) # 헤더
            for i, name in enumerate(data, 1):
                writer.writerow([i, name])
        print(f"'{filename}' 파일로 저장되었습니다.")
    except Exception as e:
        print(f"파일 저장 중 오류 발생: {e}")

if __name__ == "__main__":
    u_id = input("네이버 아이디를 입력하세요: ") if not NAVER_ID else NAVER_ID
    u_pw = input("네이버 비밀번호를 입력하세요: ") if not NAVER_PW else NAVER_PW
    keyword = input("검색할 상품명을 입력하세요: ") if not SEARCH_KEYWORD else SEARCH_KEYWORD

    driver = setup_driver()
    
    try:
        login_naver(driver, u_id, u_pw)
        product_names = collect_brand_connect_products(driver, keyword, target_count=30)
        
        if product_names:
            save_to_csv(product_names)
        else:
            print("수집된 데이터가 없습니다.")
            
    except Exception as e:
        print(f"오류 발생: {e}")
    finally:
        print("작업 완료. 브라우저를 종료하려면 엔터를 누르세요.")
        input()
        driver.quit()