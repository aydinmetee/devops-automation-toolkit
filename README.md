# DevOps Automation Toolkit

## 1. Giriş
**DevOps Automation Toolkit**, yazılım geliştirme süreçlerini hızlandırmak, tekrarlayan operasyonel görevleri otomatize etmek ve standartlaştırmak amacıyla tasarlanmış kapsamlı bir araç setidir. Bu proje, modern yazılım yaşam döngüsü (SDLC) içerisinde ihtiyaç duyulan log analizi, veritabanı yedekleme ve CI/CD pipeline süreçleri için hazır çözümler sunar.

Projenin temel hedefleri:
- **Otomasyon:** Manuel müdahaleyi en aza indirerek hata riskini azaltmak.
- **Hız:** Geliştiricilerin ve operasyon ekiplerinin işlerini daha hızlı tamamlamasını sağlamak.
- **Standartlaşma:** Farklı projelerde tutarlı araçlar ve yöntemler kullanılmasını teşvik etmek.

## 2. Modüller

Proje üç ana modülden oluşmaktadır:

### A. Log Analyzer (Python)
Sunucu log dosyalarını analiz ederek HTTP hata kodlarını (4xx, 5xx), trafik yoğunluğunu ve en çok hata üreten IP adreslerini raporlayan Python tabanlı bir araçtır.

*   **Dosya:** `python-utils/log_analyzer.py`
*   **Özellikler:**
    *   Regex tabanlı güçlü log parsing.
    *   JSON veya düz metin (Text) formatında raporlama.
    *   Standart kütüphaneler kullanılarak (harici bağımlılık gerektirmez) geliştirilmiştir.

**Kullanım Komutları:**

*Yardım menüsünü görüntülemek için:*
```bash
python python-utils/log_analyzer.py --help
```

*Bir log dosyasını analiz etmek ve metin raporu almak için:*
```bash
python python-utils/log_analyzer.py --file /var/log/nginx/access.log
```

*JSON formatında çıktı almak için:*
```bash
python python-utils/log_analyzer.py --file server.log --report-type json
```

---

### B. DB Backup (Bash)
Docker konteynerleri üzerinde çalışan veritabanları için otomatik yedekleme ve temizleme komut dosyasıdır.

*   **Dosya:** `bash-scripts/db_backup.sh`
*   **Özellikler:**
    *   **Çoklu Veritabanı Desteği:** PostgreSQL ve MySQL veritabanlarını destekler.
    *   **Retention Policy:** 7 günden eski yedek dosyalarını otomatik olarak siler.
    *   **Sıkıştırma:** Yedekleri `.sql.gz` formatında sıkıştırarak disk alanından tasarruf eder.
    *   **Hata Yönetimi:** 'Fail-fast' prensibi ile hata durumunda işlemi durdurur ve bildirim verir.

**Konfigürasyon (Ortam Değişkenleri):**
Komut dosyasını çalıştırmadan önce aşağıdaki değişkenleri `export` edebilir veya script içinde düzenleyebilirsiniz:
*   `DB_TYPE`: `postgres` veya `mysql` (Varsayılan: `postgres`)
*   `DB_NAME`: Yedeklenecek veritabanı adı.
*   `CONTAINER_NAME`: Veritabanının çalıştığı Docker konteyner adı.
*   `BACKUP_DIR`: Yedeklerin kaydedileceği dizin.

**Örnek Kullanım:**
```bash
export DB_TYPE=postgres
export CONTAINER_NAME=my-postgres-db
./bash-scripts/db_backup.sh
```

---

### C. CI/CD Templates
Java Spring Boot projeleri için hazırlanmış, endüstri standartlarında Sürekli Entegrasyon ve Sürekli Dağıtım (CI/CD) şablonlarıdır.

*   **Dizin:** `ci-cd-templates/`
*   **İçerik:**
    1.  **Jenkinsfile (Declarative Pipeline):**
        *   `Checkout`, `Build`, `Unit Tests`, `Code Quality` (SonarQube mock), ve `Docker Build` aşamalarını içerir.
        *   Pipeline bitiminde durum bildirimi yapan `post` bloğu mevcuttur.
    2.  **GitHub Actions (`github/maven-publish.yml`):**
        *   `main` dalına yapılan push ve Pull Request işlemleriyle tetiklenir.
        *   JDK 17 kurulumu ve Maven bağımlılık önbellekleme (caching) ile optimize edilmiştir.

## 3. Kurulum ve Gereksinimler

Bu araç setini kullanmak için sisteminizde aşağıdaki bileşenlerin yüklü olması önerilir:

*   **İşletim Sistemi:** Linux veya macOS (Bash scriptleri için).
*   **Python:** Sürüm 3.6 veya üzeri (Log Analyzer için).
    *   *Ekstra kütüphane kurulumu gerektirmez (Standart kütüphaneler kullanılır).*
*   **Docker:** Veritabanı yedekleme scriptinin konteynerlere erişebilmesi için gereklidir.
*   **Java & Maven:** CI/CD şablonlarını yerel ortamda test etmek isterseniz (Opsiyonel).

**Kurulum Adımları:**
1.  Projeyi klonlayın:
    ```bash
    git clone https://github.com/aydinmetee/devops-automation-toolkit.git
    cd devops-automation-toolkit
    ```
2.  Scriptlere çalıştırma izni verin:
    ```bash
    chmod +x bash-scripts/*.sh
    ```
