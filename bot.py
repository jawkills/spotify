import time
import random
import string
import sys
import json
from datetime import datetime
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.action_chains import ActionChains
from faker import Faker

# Force Unbuffered Output (Agar log muncul realtime di CLI)
sys.stdout.reconfigure(line_buffering=True)

# Patch untuk menghilangkan error "WinError 6" yang mengganggu saat exit
def _clean_del(self):
    try:
        self.quit()
    except:
        pass
uc.Chrome.__del__ = _clean_del

# Inisialisasi Faker
fake = Faker()

def log(message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}", flush=True)

def load_config():
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        log("Config.json tidak ditemukan, menggunakan default.")
        return {}
    except Exception as e:
        log(f"Gagal memuat config: {e}")
        return {}

def generate_password(length=12):
    letters = string.ascii_letters
    numbers = string.digits
    special = "!@#$%&?"
    password = [
        random.choice(letters),
        random.choice(letters),
        random.choice(numbers),
        random.choice(special)
    ]
    all_chars = letters + numbers + special
    password += random.choices(all_chars, k=length - 4)
    random.shuffle(password)
    return ''.join(password)

def random_sleep(min_s=1, max_s=3):
    time.sleep(random.uniform(min_s, max_s))

def create_spotify_account(headless=True):
    # Load Config
    config = load_config()
    email_domain = config.get('email_domain')
    
    if not email_domain:
        log("ERROR: 'email_domain' tidak ditemukan atau kosong di config.json!")
        log("Silakan atur domain email terlebih dahulu.")
        return
    
    mode = "Headless" if headless else "Browser Visible"
    log(f"Menginisialisasi ChromeDriver ({mode})...")
    
    # Setup Options
    options = uc.ChromeOptions()
    options.add_argument("--window-size=600,700")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    # Disable password manager popup
    prefs = {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False
    }
    options.add_experimental_option("prefs", prefs)
    # Jangan tunggu halaman selesai load
    options.page_load_strategy = 'none'
    
    # Inisialisasi Driver dengan undetected-chromedriver
    driver = uc.Chrome(options=options, headless=headless, use_subprocess=True)
    driver.set_window_size(600, 700)
    
    try:
        log("Membuka halaman Sign Up Spotify (Stealth Mode)...")
        driver.get("https://www.spotify.com/id/signup")
        
        log("Menunggu halaman loading...")
        random_sleep(3, 6)
        log(f"Judul Halaman: {driver.title}")
        
        wait = WebDriverWait(driver, 30)
        actions = ActionChains(driver)
        
        # Tutup cookie banner jika ada
        try:
            cookie_close = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Close'], button.onetrust-close-btn-handler, [id*='onetrust'] button")
            cookie_close.click()
            log("Cookie banner ditutup")
            random_sleep(0.5, 1)
        except:
            pass
        
        # Generate data
        username_part = ''.join(random.choices(string.ascii_lowercase, k=8))
        # Pastikan domain diawali dengan @ jika user lupa menambahkannya di config
        if not email_domain.startswith('@'):
            email_domain = '@' + email_domain
            
        email = f"{username_part}{random.randint(100, 999)}{email_domain}"
        password = generate_password()
        display_name = fake.name()
        
        day = str(random.randint(1, 28))
        month_num = random.randint(1, 12)
        month_value = str(month_num).zfill(2)
        month_names = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        month_label = month_names[month_num - 1]
        year = str(random.randint(1990, 2005))
        
        log(f"Data: {email} | {display_name}")

        # --- STEP 1: Email ---
        log("Step 1: Mengisi Email")
        try:
            email_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input#username")))
            # Simulasi gerakan mouse ke elemen
            actions.move_to_element(email_input).perform()
            random_sleep(0.5, 1)
            email_input.click()
            # Ketik perlahan
            for char in email:
                email_input.send_keys(char)
                time.sleep(random.uniform(0.05, 0.2))
        except Exception as e:
            log(f"Fallback Email: {e}")
            driver.find_element(By.XPATH, "//input[@type='email']").send_keys(email)
        
        random_sleep(1, 2)
        
        # Klik Next
        def click_next_button():
            try:
                btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='submit']")))
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                random_sleep(0.3, 0.5)
                btn.click()
                return True
            except:
                try:
                    driver.execute_script("document.querySelector('button[data-testid=\"submit\"]').click();")
                    return True
                except:
                    return False
        
        click_next_button()
        random_sleep(3, 5)  # Tunggu halaman load lebih lama

        # --- STEP 2: Password ---
        log("Step 2: Mengisi Password")
        # Tunggu sampai input password muncul dengan multiple selector
        password_input = None
        password_selectors = ["input#new-password", "input[name='new-password']", "input[type='password']"]
        for selector in password_selectors:
            try:
                password_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))
                break
            except:
                continue
        
        if not password_input:
            raise Exception("Input password tidak ditemukan")
        
        random_sleep(1, 2)
        password_input.clear()
        password_input.send_keys(password)
        random_sleep(1, 2)
        
        click_next_button()
        random_sleep(2, 4)  # Tunggu halaman load

        # --- STEP 3: Profile ---
        log("Step 3: Mengisi Profil")
        name_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input#displayName")))
        random_sleep(1, 2)
        name_input.clear()
        name_input.send_keys(display_name)
        
        day_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input#day")))
        day_input.clear()
        day_input.send_keys(day)
        
        month_select = Select(wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "select#month"))))
        try:
            month_select.select_by_value(month_value)
        except:
            month_select.select_by_index(month_num)
            
        year_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input#year")))
        year_input.clear()
        year_input.send_keys(year)
        
        # Gender
        gender_value = random.choice(["male", "female"])
        try:
            gender_label = driver.find_element(By.CSS_SELECTOR, f"label[for='gender_option_{gender_value}']")
            driver.execute_script("arguments[0].click();", gender_label)
        except:
            driver.execute_script(f"document.querySelector('label[for=\"gender_option_{gender_value}\"]').click();")
            
        random_sleep(1, 2)
        
        click_next_button()
        random_sleep(2, 4)  # Tunggu halaman load

        # --- STEP 4: Terms ---
        log("Step 4: Terms & Conditions")
        random_sleep(2, 4)
        
        # Tutup cookie banner jika masih ada
        try:
            cookie_close = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Close'], button.onetrust-close-btn-handler, [class*='close']")
            driver.execute_script("arguments[0].click();", cookie_close)
            log("Cookie banner ditutup")
            random_sleep(0.5, 1)
        except:
            pass
        
        # Checkboxes
        checkboxes = driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
        for cb in checkboxes:
            try:
                driver.execute_script("arguments[0].click();", cb)
                random_sleep(0.2, 0.5)
            except:
                pass
                
        # Simpan data SEBELUM submit akhir
        filename = "akun_spotify.txt"
        with open(filename, "a", encoding="utf-8") as f:
            f.write("=" * 50 + "\n")
            f.write(f"Email: {email}\n")
            f.write(f"Password: {password}\n")
            f.write(f"Nama: {display_name}\n")
            f.write(f"TTL: {day} {month_label} {year}\n")
            f.write("Status: Menunggu Submit Akhir\n")
            f.write("=" * 50 + "\n\n")
            
        log("Data tersimpan. Mencoba submit akhir...")
        
        # Submit Akhir - scroll ke tombol dan klik
        signup_selectors = [
            "button[data-testid='submit']",
            "button[type='submit']"
        ]
        for selector in signup_selectors:
            try:
                btn = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                random_sleep(0.5, 1)
                driver.execute_script("arguments[0].click();", btn)
                log("Tombol Sign Up diklik.")
                break
            except:
                continue
        
        # Catat waktu mulai
        start_time = time.time()
        log("Mendeteksi redirect...")
                
        # Multi-method redirect detection - race condition
        import threading
        
        result = {"success": False, "method": None, "url": None, "time": None}
        stop_event = threading.Event()
        
        def method1_url_polling():
            """Method 1: URL polling dengan interval cepat"""
            while not stop_event.is_set():
                try:
                    url = driver.execute_script("return window.location.href;")
                    if "signup" not in url:
                        if not result["success"]:
                            result["success"] = True
                            result["method"] = "URL Polling"
                            result["url"] = url
                            result["time"] = time.time() - start_time
                            stop_event.set()
                        return
                except:
                    pass
                time.sleep(0.1)
        
        def method2_title_change():
            """Method 2: Detect title change"""
            while not stop_event.is_set():
                try:
                    title = driver.title
                    if "Sign up" not in title and "signup" not in title.lower():
                        if not result["success"]:
                            result["success"] = True
                            result["method"] = "Title Change"
                            result["url"] = driver.execute_script("return window.location.href;")
                            result["time"] = time.time() - start_time
                            stop_event.set()
                        return
                except:
                    pass
                time.sleep(0.1)
        
        def method3_element_disappear():
            """Method 3: Detect signup form disappear"""
            while not stop_event.is_set():
                try:
                    # Cek apakah form signup masih ada
                    forms = driver.find_elements(By.CSS_SELECTOR, "form[data-testid='signup-form'], input[type='checkbox']")
                    if len(forms) == 0:
                        if not result["success"]:
                            result["success"] = True
                            result["method"] = "Element Disappear"
                            result["url"] = driver.execute_script("return window.location.href;")
                            result["time"] = time.time() - start_time
                            stop_event.set()
                        return
                except:
                    pass
                time.sleep(0.1)
        
        # Jalankan semua method secara parallel
        threads = [
            threading.Thread(target=method1_url_polling, daemon=True),
            threading.Thread(target=method2_title_change, daemon=True),
            threading.Thread(target=method3_element_disappear, daemon=True),
        ]
        
        for t in threads:
            t.start()
        
        # Tunggu max 30 detik
        stop_event.wait(timeout=30)
        stop_event.set()  # Stop semua thread
        
        if result["success"]:
            log(f"Redirect Sukses! [{result['method']}] ({result['time']:.2f}s)")
            log(f"URL: {result['url'][:60]}...")
            update_file_status(filename, email, "BERHASIL")
            log("AKUN BERHASIL DIBUAT!")
        else:
            log("Tidak ada redirect (mungkin tertahan CAPTCHA), tapi data sudah tersimpan.")

    except Exception as e:
        log(f"Error: {e}")
    finally:
        try:
            driver.quit()
        except:
            pass

def update_file_status(filename, target_email, new_status):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        with open(filename, 'w', encoding='utf-8') as f:
            email_found = False
            for line in lines:
                if f"Email: {target_email}" in line:
                    email_found = True
                
                if email_found and "Status: Menunggu Submit Akhir" in line:
                    line = f"Status: {new_status}\n"
                    email_found = False # Reset
                
                f.write(line)
    except Exception as e:
        log(f"Gagal update status file: {e}")

def run_batch(count, delay_min, delay_max, headless=True):
    """Jalankan pembuatan akun secara batch"""
    log(f"=== BATCH MODE: {count} akun ===")
    log(f"Delay antar akun: {delay_min}-{delay_max} detik")
    
    success_count = 0
    fail_count = 0
    
    for i in range(1, count + 1):
        log(f"\n{'='*50}")
        log(f"AKUN {i}/{count}")
        log(f"{'='*50}")
        
        try:
            create_spotify_account(headless=headless)
            success_count += 1
        except Exception as e:
            log(f"Error pada akun {i}: {e}")
            fail_count += 1
        
        # Delay antar akun (kecuali akun terakhir)
        if i < count:
            delay = random.randint(delay_min, delay_max)
            log(f"Menunggu {delay} detik sebelum akun berikutnya...")
            time.sleep(delay)
    
    log(f"\n{'='*50}")
    log(f"BATCH SELESAI!")
    log(f"Berhasil: {success_count} | Gagal: {fail_count}")
    log(f"{'='*50}")

def main():
    print("\n" + "="*50)
    print("   SPOTIFY ACCOUNT CREATOR BOT")
    print("="*50 + "\n")
    
    # Tanya jumlah akun
    while True:
        try:
            count = input("Berapa akun yang mau dibuat? [default: 1]: ").strip()
            if count == "":
                count = 1
            else:
                count = int(count)
            if count < 1:
                print("Minimal 1 akun!")
                continue
            break
        except ValueError:
            print("Masukkan angka yang valid!")
    
    # Tanya show browser atau tidak
    show_browser_input = input("Tampilkan browser? (y/n) [default: n]: ").strip().lower()
    headless = show_browser_input != "y"
    
    # Jika lebih dari 1, tanya delay
    delay_min = 30
    delay_max = 60
    
    if count > 1:
        print(f"\nDelay antar pembuatan akun (untuk menghindari deteksi)")
        
        while True:
            try:
                delay_min_input = input("Delay minimum (detik) [default: 30]: ").strip()
                if delay_min_input == "":
                    delay_min = 30
                else:
                    delay_min = int(delay_min_input)
                if delay_min < 0:
                    print("Delay tidak boleh negatif!")
                    continue
                break
            except ValueError:
                print("Masukkan angka yang valid!")
        
        while True:
            try:
                delay_max_input = input(f"Delay maksimum (detik) [default: 60]: ").strip()
                if delay_max_input == "":
                    delay_max = 60
                else:
                    delay_max = int(delay_max_input)
                if delay_max < delay_min:
                    print(f"Delay maksimum harus >= {delay_min}!")
                    continue
                break
            except ValueError:
                print("Masukkan angka yang valid!")
    
    # Konfirmasi
    print(f"\n{'='*50}")
    print(f"Jumlah akun: {count}")
    print(f"Mode: {'Headless' if headless else 'Browser Visible'}")
    if count > 1:
        print(f"Delay: {delay_min}-{delay_max} detik")
    print(f"{'='*50}")
    
    confirm = input("\nLanjutkan? (y/n) [default: y]: ").strip().lower()
    if confirm == "n":
        print("Dibatalkan.")
        return
    
    print()
    
    # Jalankan
    if count > 1:
        run_batch(count, delay_min, delay_max, headless=headless)
    else:
        create_spotify_account(headless=headless)

if __name__ == "__main__":
    main()
