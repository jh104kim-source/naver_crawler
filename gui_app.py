import sys
import time
import csv
import threading
import pyperclip
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ==========================================
# 크롤링 로직 (GUI 연동을 위해 수정됨)
# ==========================================

class NaverCrawler:
    def __init__(self, log_callback):
        self.log = log_callback # GUI에 로그를 찍기 위한 콜백 함수
        self.driver = None
        self.is_running = False

    def setup_driver(self):
        options = webdriver.ChromeOptions()
        options.add_experimental_option("detach", True)
        options.add_argument("--log-level=3")
        options.add_argument("--start-maximized")
        
        # PyInstaller로 빌드 시 콘솔 창 숨기기 위한 옵션 (필요 시)
        # options.add_argument("--headless") # 헤드리스 모드는 캡차에 취약할 수 있어 제외
        
        driver = webdriver.Chrome(options=options)
        driver.implicitly_wait(10)
        return driver

    def run(self, user_id, user_pw, keyword, target_count=30):
        self.is_running = True
        try:
            self.log("브라우저를 실행합니다...")
            self.driver = self.setup_driver()

            # 1. 로그인
            self.login_naver(user_id, user_pw)
            
            # 2. 수집
            if self.is_running:
                data = self.collect_products(keyword, target_count)
                
                # 3. 저장
                if data:
                    self.save_to_csv(data)
                else:
                    self.log("수집된 데이터가 없습니다.")
        except Exception as e:
            self.log(f"[오류] {str(e)}")
        finally:
            if self.driver:
                self.log("작업 종료. 브라우저를 닫습니다.")
                self.driver.quit()
            self.is_running = False
            self.log("=== 모든 작업이 완료되었습니다 ===")

    def login_naver(self, user_id, user_pw):
        self.log("네이버 로그인 페이지 이동 중...")
        self.driver.get("https://nid.naver.com/nidlogin.login")
        time.sleep(2)

        try:
            # 아이디
            id_input = self.driver.find_element(By.ID, "id")
            id_input.click()
            pyperclip.copy(user_id)
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
            time.sleep(1)

            # 비밀번호
            pw_input = self.driver.find_element(By.ID, "pw")
            pw_input.click()
            pyperclip.copy(user_pw)
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
            time.sleep(1)

            # 로그인 버튼
            self.driver.find_element(By.ID, "log.login").click()
            self.log("로그인 시도 완료. (2차 인증 필요 시 직접 승인해주세요)")
            time.sleep(5) 
        except Exception as e:
            raise Exception(f"로그인 실패: {e}")

    def collect_products(self, keyword, target_count):
        self.log(f"브랜드 커넥트 이동 및 '{keyword}' 검색 준비...")
        self.driver.get("https://brandconnect.naver.com/")
        time.sleep(3)

        # 팝업 닫기
        try:
            popup_selector = "button.BannerPopup_btn_no_see__JRrR4"
            wait_popup = WebDriverWait(self.driver, 5)
            close_btn = wait_popup.until(EC.element_to_be_clickable((By.CSS_SELECTOR, popup_selector)))
            close_btn.click()
            self.log("팝업 닫기 완료.")
            time.sleep(1)
        except:
            self.log("팝업이 없거나 이미 닫혔습니다.")

        # 검색
        try:
            search_selector = "input.TextInput_input__LGA4i"
            wait = WebDriverWait(self.driver, 15)
            search_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, search_selector)))
            
            search_input.click()
            time.sleep(0.5)
            search_input.clear()
            search_input.send_keys(keyword)
            search_input.send_keys(Keys.ENTER)
            self.log("검색어 입력 완료.")
            time.sleep(3)
        except Exception as e:
            raise Exception(f"검색창 찾기 실패: {e}")

        # 수집
        self.log("상품명 수집 시작...")
        collected_data = []
        product_selector = "span.ProductItem_ell__9YeTU"
        body = self.driver.find_element(By.TAG_NAME, "body")
        
        start_time = time.time()
        while len(collected_data) < target_count and self.is_running:
            if time.time() - start_time > 180: # 3분 타임아웃
                self.log("시간 초과로 중단합니다.")
                break

            elements = self.driver.find_elements(By.CSS_SELECTOR, product_selector)
            
            for el in elements:
                try:
                    name = el.text.strip()
                    if name and name not in collected_data:
                        collected_data.append(name)
                        self.log(f"수집({len(collected_data)}/{target_count}): {name}")
                        if len(collected_data) >= target_count:
                            break
                except:
                    continue
            
            if len(collected_data) >= target_count:
                break
                
            body.send_keys(Keys.PAGE_DOWN)
            time.sleep(1)

        return collected_data

    def save_to_csv(self, data):
        filename = "products.csv"
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(["번호", "상품명"])
                for i, name in enumerate(data, 1):
                    writer.writerow([i, name])
            self.log(f"파일 저장 완료: {filename}")
            messagebox.showinfo("성공", f"수집이 완료되었습니다.\n저장된 파일: {filename}")
        except Exception as e:
            self.log(f"파일 저장 실패: {e}")

# ==========================================
# GUI (Tkinter)
# ==========================================

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("네이버 브랜드커넥트 수집기")
        self.geometry("500x550")
        self.configure(bg="#f0f0f0")

        self.crawler = None
        self.create_widgets()

    def create_widgets(self):
        # 스타일 설정
        style = ttk.Style()
        style.configure("TLabel", background="#f0f0f0", font=("맑은 고딕", 10))
        style.configure("TButton", font=("맑은 고딕", 10, "bold"))

        # 메인 프레임
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill="both", expand=True)

        # 1. 아이디
        ttk.Label(main_frame, text="네이버 아이디:").grid(row=0, column=0, sticky="w", pady=5)
        self.entry_id = ttk.Entry(main_frame, width=40)
        self.entry_id.grid(row=0, column=1, pady=5)

        # 2. 비밀번호
        ttk.Label(main_frame, text="네이버 비밀번호:").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_pw = ttk.Entry(main_frame, width=40, show="*")
        self.entry_pw.grid(row=1, column=1, pady=5)

        # 3. 검색어
        ttk.Label(main_frame, text="검색 상품명:").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_keyword = ttk.Entry(main_frame, width=40)
        self.entry_keyword.grid(row=2, column=1, pady=5)
        
        # 4. 수집 개수
        ttk.Label(main_frame, text="수집 개수:").grid(row=3, column=0, sticky="w", pady=5)
        self.entry_count = ttk.Entry(main_frame, width=10)
        self.entry_count.insert(0, "30")
        self.entry_count.grid(row=3, column=1, sticky="w", pady=5)

        # 5. 실행 버튼
        self.btn_start = ttk.Button(main_frame, text="수집 시작", command=self.start_crawling)
        self.btn_start.grid(row=4, column=0, columnspan=2, pady=20, sticky="ew")

        # 6. 로그 창
        lbl_log = ttk.Label(main_frame, text="진행 상황:")
        lbl_log.grid(row=5, column=0, sticky="w")
        
        self.log_area = scrolledtext.ScrolledText(main_frame, height=12, font=("맑은 고딕", 9))
        self.log_area.grid(row=6, column=0, columnspan=2, sticky="ew", pady=5)

    def log(self, message):
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)

    def start_crawling(self):
        uid = self.entry_id.get().strip()
        upw = self.entry_pw.get().strip()
        keyword = self.entry_keyword.get().strip()
        
        try:
            count = int(self.entry_count.get().strip())
        except:
            messagebox.showerror("오류", "수집 개수는 숫자여야 합니다.")
            return

        if not uid or not upw or not keyword:
            messagebox.showwarning("경고", "아이디, 비밀번호, 검색어를 모두 입력해주세요.")
            return

        # UI 비활성화
        self.btn_start.config(state="disabled")
        self.log_area.delete(1.0, tk.END)
        self.log("작업을 시작합니다...")

        # 스레드로 실행 (GUI 멈춤 방지)
        self.crawler = NaverCrawler(self.log)
        t = threading.Thread(target=self.run_thread, args=(uid, upw, keyword, count))
        t.daemon = True
        t.start()

    def run_thread(self, uid, upw, keyword, count):
        self.crawler.run(uid, upw, keyword, count)
        # 작업 완료 후 버튼 활성화
        self.btn_start.config(state="normal")

if __name__ == "__main__":
    app = App()
    app.mainloop()
