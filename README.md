# FileMaster

Python ve PySide6 ile yazılmış masaüstü dosya yöneticisi.

**Proje sayfası ve canlı deneme:** [talhakrho.com.tr/projeler/filemaster](https://talhakrho.com.tr/projeler/filemaster/)

## Ne yapar?

- **Dashboard:** Disk kullanımını özetler.
- **Dosya gezgini:** Klasörlerde gezinir, dosyaları listeler.
- **Arama:** Dosya arar.
- **Yinelenen dosyalar:** Aynı içerikteki dosyaları bulur.
- **Büyük dosyalar:** Disk alanını en çok dolduran dosyaları listeler.
- **Disk analizi:** Klasör boyutlarını gösterir.
- **Ayarlar:** Uygulama tercihlerini tutar.

## Teknolojiler

- Python 3
- PySide6 (Qt masaüstü arayüzü)
- PyInstaller (Windows `.exe` paketi için)

## Kurulum

```bash
git clone https://github.com/talhakrho/FileMaster.git
cd FileMaster

# Sanal ortam (isteğe bağlı ama önerilir)
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

pip install PySide6
python main.py
```

### Windows için .exe üretme (isteğe bağlı)

```bash
pip install pyinstaller
pyinstaller FileMaster.spec
```

Çıktı `dist/FileMaster/` klasörüne gelir.

## Notlar

- Depoda `requirements.txt` yok; tek bağımlılık `PySide6`'dır.
- Uygulama Windows'ta geliştirildi ve test edildi.
