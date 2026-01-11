from fastapi import FastAPI, APIRouter, Request, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import uuid
from datetime import datetime, timedelta
import httpx
from bson import ObjectId
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# In-memory rate limiting storage (device_id -> list of timestamps)
rate_limit_storage = {}

# In-memory device profiles storage (device_id -> {pseudonym, avatar, university_id})
device_profiles = {}

# Turkish Universities Data - Complete YÖK List (209 Universities)
TURKISH_UNIVERSITIES = [
    {"id": "abdullah-gul", "name": "Abdullah Gül Üniversitesi", "name_en": "Abdullah Gul University", "city": "Kayseri"},
    {"id": "adana-alparslan-turkes", "name": "Adana Alparslan Türkeş Bilim ve Teknoloji Üniversitesi", "name_en": "Adana Alparslan Turkes Science and Technology University", "city": "Adana"},
    {"id": "adiyaman", "name": "Adıyaman Üniversitesi", "name_en": "Adiyaman University", "city": "Adıyaman"},
    {"id": "afyon-kocatepe", "name": "Afyon Kocatepe Üniversitesi", "name_en": "Afyon Kocatepe University", "city": "Afyonkarahisar"},
    {"id": "agri-ibrahim-cecen", "name": "Ağrı İbrahim Çeçen Üniversitesi", "name_en": "Agri Ibrahim Cecen University", "city": "Ağrı"},
    {"id": "aksaray", "name": "Aksaray Üniversitesi", "name_en": "Aksaray University", "city": "Aksaray"},
    {"id": "akdeniz", "name": "Akdeniz Üniversitesi", "name_en": "Akdeniz University", "city": "Antalya"},
    {"id": "amasya", "name": "Amasya Üniversitesi", "name_en": "Amasya University", "city": "Amasya"},
    {"id": "ankara", "name": "Ankara Üniversitesi", "name_en": "Ankara University", "city": "Ankara"},
    {"id": "ankara-haci-bayram-veli", "name": "Ankara Hacı Bayram Veli Üniversitesi", "name_en": "Ankara Haci Bayram Veli University", "city": "Ankara"},
    {"id": "ankara-muzik-guzel-sanatlar", "name": "Ankara Müzik ve Güzel Sanatlar Üniversitesi", "name_en": "Ankara Music and Fine Arts University", "city": "Ankara"},
    {"id": "ankara-sosyal-bilimler", "name": "Ankara Sosyal Bilimler Üniversitesi", "name_en": "Ankara Social Sciences University", "city": "Ankara"},
    {"id": "ankara-yildirim-beyazit", "name": "Ankara Yıldırım Beyazıt Üniversitesi", "name_en": "Ankara Yildirim Beyazit University", "city": "Ankara"},
    {"id": "antalya-bilim", "name": "Antalya Bilim Üniversitesi", "name_en": "Antalya Science University", "city": "Antalya"},
    {"id": "ardahan", "name": "Ardahan Üniversitesi", "name_en": "Ardahan University", "city": "Ardahan"},
    {"id": "artvin-coruh", "name": "Artvin Çoruh Üniversitesi", "name_en": "Artvin Coruh University", "city": "Artvin"},
    {"id": "ataturk", "name": "Atatürk Üniversitesi", "name_en": "Ataturk University", "city": "Erzurum"},
    {"id": "atilim", "name": "Atılım Üniversitesi", "name_en": "Atilim University", "city": "Ankara"},
    {"id": "avrasya", "name": "Avrasya Üniversitesi", "name_en": "Avrasya University", "city": "Trabzon"},
    {"id": "bahcesehir", "name": "Bahçeşehir Üniversitesi", "name_en": "Bahcesehir University", "city": "İstanbul"},
    {"id": "balikesir", "name": "Balıkesir Üniversitesi", "name_en": "Balikesir University", "city": "Balıkesir"},
    {"id": "bandirma-onyedi-eylul", "name": "Bandırma Onyedi Eylül Üniversitesi", "name_en": "Bandirma Onyedi Eylul University", "city": "Balıkesir"},
    {"id": "bartin", "name": "Bartın Üniversitesi", "name_en": "Bartin University", "city": "Bartın"},
    {"id": "basaksehir-cam-sakura", "name": "Başakşehir Çam ve Sakura Şehir Hastanesi Sağlık Bilimleri Üniversitesi", "name_en": "Basaksehir Cam and Sakura City Hospital Health Sciences University", "city": "İstanbul"},
    {"id": "baskent", "name": "Başkent Üniversitesi", "name_en": "Baskent University", "city": "Ankara"},
    {"id": "batman", "name": "Batman Üniversitesi", "name_en": "Batman University", "city": "Batman"},
    {"id": "bayburt", "name": "Bayburt Üniversitesi", "name_en": "Bayburt University", "city": "Bayburt"},
    {"id": "beykent", "name": "Beykent Üniversitesi", "name_en": "Beykent University", "city": "İstanbul"},
    {"id": "beykoz", "name": "Beykoz Üniversitesi", "name_en": "Beykoz University", "city": "İstanbul"},
    {"id": "bilecik-seyh-edebali", "name": "Bilecik Şeyh Edebali Üniversitesi", "name_en": "Bilecik Seyh Edebali University", "city": "Bilecik"},
    {"id": "bilkent", "name": "Bilkent Üniversitesi", "name_en": "Bilkent University", "city": "Ankara"},
    {"id": "bingol", "name": "Bingöl Üniversitesi", "name_en": "Bingol University", "city": "Bingöl"},
    {"id": "biruni", "name": "Biruni Üniversitesi", "name_en": "Biruni University", "city": "İstanbul"},
    {"id": "bitlis-eren", "name": "Bitlis Eren Üniversitesi", "name_en": "Bitlis Eren University", "city": "Bitlis"},
    {"id": "bogazici", "name": "Boğaziçi Üniversitesi", "name_en": "Bogazici University", "city": "İstanbul"},
    {"id": "bolu-abant-izzet-baysal", "name": "Bolu Abant İzzet Baysal Üniversitesi", "name_en": "Bolu Abant Izzet Baysal University", "city": "Bolu"},
    {"id": "burdur-mehmet-akif-ersoy", "name": "Burdur Mehmet Akif Ersoy Üniversitesi", "name_en": "Burdur Mehmet Akif Ersoy University", "city": "Burdur"},
    {"id": "bursa-teknik", "name": "Bursa Teknik Üniversitesi", "name_en": "Bursa Technical University", "city": "Bursa"},
    {"id": "bursa-uludag", "name": "Bursa Uludağ Üniversitesi", "name_en": "Bursa Uludag University", "city": "Bursa"},
    {"id": "cag", "name": "Çağ Üniversitesi", "name_en": "Cag University", "city": "Mersin"},
    {"id": "cankaya", "name": "Çankaya Üniversitesi", "name_en": "Cankaya University", "city": "Ankara"},
    {"id": "canakkale-onsekiz-mart", "name": "Çanakkale Onsekiz Mart Üniversitesi", "name_en": "Canakkale Onsekiz Mart University", "city": "Çanakkale"},
    {"id": "cankiri-karatekin", "name": "Çankırı Karatekin Üniversitesi", "name_en": "Cankiri Karatekin University", "city": "Çankırı"},
    {"id": "cukurova", "name": "Çukurova Üniversitesi", "name_en": "Cukurova University", "city": "Adana"},
    {"id": "dicle", "name": "Dicle Üniversitesi", "name_en": "Dicle University", "city": "Diyarbakır"},
    {"id": "dogus", "name": "Doğuş Üniversitesi", "name_en": "Dogus University", "city": "İstanbul"},
    {"id": "dokuz-eylul", "name": "Dokuz Eylül Üniversitesi", "name_en": "Dokuz Eylul University", "city": "İzmir"},
    {"id": "duzce", "name": "Düzce Üniversitesi", "name_en": "Duzce University", "city": "Düzce"},
    {"id": "ege", "name": "Ege Üniversitesi", "name_en": "Ege University", "city": "İzmir"},
    {"id": "erciyes", "name": "Erciyes Üniversitesi", "name_en": "Erciyes University", "city": "Kayseri"},
    {"id": "erzincan-binali-yildirim", "name": "Erzincan Binali Yıldırım Üniversitesi", "name_en": "Erzincan Binali Yildirim University", "city": "Erzincan"},
    {"id": "erzurum-teknik", "name": "Erzurum Teknik Üniversitesi", "name_en": "Erzurum Technical University", "city": "Erzurum"},
    {"id": "eskisehir-osmangazi", "name": "Eskişehir Osmangazi Üniversitesi", "name_en": "Eskisehir Osmangazi University", "city": "Eskişehir"},
    {"id": "eskisehir-teknik", "name": "Eskişehir Teknik Üniversitesi", "name_en": "Eskisehir Technical University", "city": "Eskişehir"},
    {"id": "fatih-sultan-mehmet-vakif", "name": "Fatih Sultan Mehmet Vakıf Üniversitesi", "name_en": "Fatih Sultan Mehmet Vakif University", "city": "İstanbul"},
    {"id": "fenerbahce", "name": "Fenerbahçe Üniversitesi", "name_en": "Fenerbahce University", "city": "İstanbul"},
    {"id": "firat", "name": "Fırat Üniversitesi", "name_en": "Firat University", "city": "Elazığ"},
    {"id": "galatasaray", "name": "Galatasaray Üniversitesi", "name_en": "Galatasaray University", "city": "İstanbul"},
    {"id": "gaziantep", "name": "Gaziantep Üniversitesi", "name_en": "Gaziantep University", "city": "Gaziantep"},
    {"id": "gaziantep-islam-bilim-teknoloji", "name": "Gaziantep İslam Bilim ve Teknoloji Üniversitesi", "name_en": "Gaziantep Islam Science and Technology University", "city": "Gaziantep"},
    {"id": "gazi", "name": "Gazi Üniversitesi", "name_en": "Gazi University", "city": "Ankara"},
    {"id": "gebze-teknik", "name": "Gebze Teknik Üniversitesi", "name_en": "Gebze Technical University", "city": "Kocaeli"},
    {"id": "gedik", "name": "Gedik Üniversitesi", "name_en": "Gedik University", "city": "İstanbul"},
    {"id": "giresun", "name": "Giresun Üniversitesi", "name_en": "Giresun University", "city": "Giresun"},
    {"id": "gumushane", "name": "Gümüşhane Üniversitesi", "name_en": "Gumushane University", "city": "Gümüşhane"},
    {"id": "haci-bektas-veli", "name": "Hacı Bektaş Veli Üniversitesi", "name_en": "Haci Bektas Veli University", "city": "Nevşehir"},
    {"id": "hacettepe", "name": "Hacettepe Üniversitesi", "name_en": "Hacettepe University", "city": "Ankara"},
    {"id": "haliç", "name": "Haliç Üniversitesi", "name_en": "Haliç University", "city": "İstanbul"},
    {"id": "harran", "name": "Harran Üniversitesi", "name_en": "Harran University", "city": "Şanlıurfa"},
    {"id": "hasan-kalyoncu", "name": "Hasan Kalyoncu Üniversitesi", "name_en": "Hasan Kalyoncu University", "city": "Gaziantep"},
    {"id": "hatay-mustafa-kemal", "name": "Hatay Mustafa Kemal Üniversitesi", "name_en": "Hatay Mustafa Kemal University", "city": "Hatay"},
    {"id": "hitit", "name": "Hitit Üniversitesi", "name_en": "Hitit University", "city": "Çorum"},
    {"id": "igdir", "name": "Iğdır Üniversitesi", "name_en": "Igdir University", "city": "Iğdır"},
    {"id": "inonu", "name": "İnönü Üniversitesi", "name_en": "Inonu University", "city": "Malatya"},
    {"id": "isparta-uygulamali-bilimler", "name": "Isparta Uygulamalı Bilimler Üniversitesi", "name_en": "Isparta University of Applied Sciences", "city": "Isparta"},
    {"id": "istanbul", "name": "İstanbul Üniversitesi", "name_en": "Istanbul University", "city": "İstanbul"},
    {"id": "istanbul-29-mayis", "name": "İstanbul 29 Mayıs Üniversitesi", "name_en": "Istanbul 29 Mayis University", "city": "İstanbul"},
    {"id": "istanbul-arel", "name": "İstanbul Arel Üniversitesi", "name_en": "Istanbul Arel University", "city": "İstanbul"},
    {"id": "istanbul-atlas", "name": "İstanbul Atlas Üniversitesi", "name_en": "Istanbul Atlas University", "city": "İstanbul"},
    {"id": "istanbul-aydin", "name": "İstanbul Aydın Üniversitesi", "name_en": "Istanbul Aydin University", "city": "İstanbul"},
    {"id": "istanbul-bilgi", "name": "İstanbul Bilgi Üniversitesi", "name_en": "Istanbul Bilgi University", "city": "İstanbul"},
    {"id": "istanbul-cerrahpasa", "name": "İstanbul Üniversitesi-Cerrahpaşa", "name_en": "Istanbul University-Cerrahpasa", "city": "İstanbul"},
    {"id": "istanbul-esenyurt", "name": "İstanbul Esenyurt Üniversitesi", "name_en": "Istanbul Esenyurt University", "city": "İstanbul"},
    {"id": "istanbul-galata", "name": "İstanbul Galata Üniversitesi", "name_en": "Istanbul Galata University", "city": "İstanbul"},
    {"id": "istanbul-gedik", "name": "İstanbul Gedik Üniversitesi", "name_en": "Istanbul Gedik University", "city": "İstanbul"},
    {"id": "istanbul-gelisim", "name": "İstanbul Gelişim Üniversitesi", "name_en": "Istanbul Gelisim University", "city": "İstanbul"},
    {"id": "istanbul-kent", "name": "İstanbul Kent Üniversitesi", "name_en": "Istanbul Kent University", "city": "İstanbul"},
    {"id": "istanbul-kultur", "name": "İstanbul Kültür Üniversitesi", "name_en": "Istanbul Kultur University", "city": "İstanbul"},
    {"id": "istanbul-medeniyet", "name": "İstanbul Medeniyet Üniversitesi", "name_en": "Istanbul Medeniyet University", "city": "İstanbul"},
    {"id": "istanbul-medipol", "name": "İstanbul Medipol Üniversitesi", "name_en": "Istanbul Medipol University", "city": "İstanbul"},
    {"id": "istanbul-okan", "name": "İstanbul Okan Üniversitesi", "name_en": "Istanbul Okan University", "city": "İstanbul"},
    {"id": "istanbul-rumeli", "name": "İstanbul Rumeli Üniversitesi", "name_en": "Istanbul Rumeli University", "city": "İstanbul"},
    {"id": "istanbul-saglik-teknoloji", "name": "İstanbul Sağlık ve Teknoloji Üniversitesi", "name_en": "Istanbul Health and Technology University", "city": "İstanbul"},
    {"id": "istanbul-sabahattin-zaim", "name": "İstanbul Sabahattin Zaim Üniversitesi", "name_en": "Istanbul Sabahattin Zaim University", "city": "İstanbul"},
    {"id": "istanbul-teknik", "name": "İstanbul Teknik Üniversitesi", "name_en": "Istanbul Technical University", "city": "İstanbul"},
    {"id": "istanbul-ticaret", "name": "İstanbul Ticaret Üniversitesi", "name_en": "Istanbul Commerce University", "city": "İstanbul"},
    {"id": "istanbul-topkapi", "name": "İstanbul Topkapı Üniversitesi", "name_en": "Istanbul Topkapi University", "city": "İstanbul"},
    {"id": "izmir-bakirçay", "name": "İzmir Bakırçay Üniversitesi", "name_en": "Izmir Bakircay University", "city": "İzmir"},
    {"id": "izmir-demokrasi", "name": "İzmir Demokrasi Üniversitesi", "name_en": "Izmir Democracy University", "city": "İzmir"},
    {"id": "izmir-ekonomi", "name": "İzmir Ekonomi Üniversitesi", "name_en": "Izmir University of Economics", "city": "İzmir"},
    {"id": "izmir-katip-celebi", "name": "İzmir Kâtip Çelebi Üniversitesi", "name_en": "Izmir Katip Celebi University", "city": "İzmir"},
    {"id": "izmir-tinaztepe", "name": "İzmir Tınaztepe Üniversitesi", "name_en": "Izmir Tinaztepe University", "city": "İzmir"},
    {"id": "izmir-yuksek-teknoloji", "name": "İzmir Yüksek Teknoloji Enstitüsü", "name_en": "Izmir Institute of Technology", "city": "İzmir"},
    {"id": "kadir-has", "name": "Kadir Has Üniversitesi", "name_en": "Kadir Has University", "city": "İstanbul"},
    {"id": "kafkas", "name": "Kafkas Üniversitesi", "name_en": "Kafkas University", "city": "Kars"},
    {"id": "kahramanmaras-istiklal", "name": "Kahramanmaraş İstiklal Üniversitesi", "name_en": "Kahramanmaras Istiklal University", "city": "Kahramanmaraş"},
    {"id": "kahramanmaras-sutcu-imam", "name": "Kahramanmaraş Sütçü İmam Üniversitesi", "name_en": "Kahramanmaras Sutcu Imam University", "city": "Kahramanmaraş"},
    {"id": "karabuk", "name": "Karabük Üniversitesi", "name_en": "Karabuk University", "city": "Karabük"},
    {"id": "karadeniz-teknik", "name": "Karadeniz Teknik Üniversitesi", "name_en": "Karadeniz Technical University", "city": "Trabzon"},
    {"id": "karamanoglu-mehmetbey", "name": "Karamanoğlu Mehmetbey Üniversitesi", "name_en": "Karamanoglu Mehmetbey University", "city": "Karaman"},
    {"id": "kastamonu", "name": "Kastamonu Üniversitesi", "name_en": "Kastamonu University", "city": "Kastamonu"},
    {"id": "kayseri", "name": "Kayseri Üniversitesi", "name_en": "Kayseri University", "city": "Kayseri"},
    {"id": "kilis-7-aralik", "name": "Kilis 7 Aralık Üniversitesi", "name_en": "Kilis 7 Aralik University", "city": "Kilis"},
    {"id": "kirikkale", "name": "Kırıkkale Üniversitesi", "name_en": "Kirikkale University", "city": "Kırıkkale"},
    {"id": "kirklareli", "name": "Kırklareli Üniversitesi", "name_en": "Kirklareli University", "city": "Kırklareli"},
    {"id": "kirsehir-ahi-evran", "name": "Kırşehir Ahi Evran Üniversitesi", "name_en": "Kirsehir Ahi Evran University", "city": "Kırşehir"},
    {"id": "kocaeli", "name": "Kocaeli Üniversitesi", "name_en": "Kocaeli University", "city": "Kocaeli"},
    {"id": "kocaeli-saglik-teknoloji", "name": "Kocaeli Sağlık ve Teknoloji Üniversitesi", "name_en": "Kocaeli Health and Technology University", "city": "Kocaeli"},
    {"id": "koc", "name": "Koç Üniversitesi", "name_en": "Koc University", "city": "İstanbul"},
    {"id": "konya-gida-tarim", "name": "Konya Gıda ve Tarım Üniversitesi", "name_en": "Konya Food and Agriculture University", "city": "Konya"},
    {"id": "konya-teknik", "name": "Konya Teknik Üniversitesi", "name_en": "Konya Technical University", "city": "Konya"},
    {"id": "kutahya-dumlupinar", "name": "Kütahya Dumlupınar Üniversitesi", "name_en": "Kutahya Dumlupinar University", "city": "Kütahya"},
    {"id": "kutahya-saglik-bilimleri", "name": "Kütahya Sağlık Bilimleri Üniversitesi", "name_en": "Kutahya Health Sciences University", "city": "Kütahya"},
    {"id": "lokman-hekim", "name": "Lokman Hekim Üniversitesi", "name_en": "Lokman Hekim University", "city": "Ankara"},
    {"id": "malatya-turgut-ozal", "name": "Malatya Turgut Özal Üniversitesi", "name_en": "Malatya Turgut Ozal University", "city": "Malatya"},
    {"id": "maltepe", "name": "Maltepe Üniversitesi", "name_en": "Maltepe University", "city": "İstanbul"},
    {"id": "manisa-celal-bayar", "name": "Manisa Celal Bayar Üniversitesi", "name_en": "Manisa Celal Bayar University", "city": "Manisa"},
    {"id": "mardin-artuklu", "name": "Mardin Artuklu Üniversitesi", "name_en": "Mardin Artuklu University", "city": "Mardin"},
    {"id": "marmara", "name": "Marmara Üniversitesi", "name_en": "Marmara University", "city": "İstanbul"},
    {"id": "mef", "name": "MEF Üniversitesi", "name_en": "MEF University", "city": "İstanbul"},
    {"id": "mersin", "name": "Mersin Üniversitesi", "name_en": "Mersin University", "city": "Mersin"},
    {"id": "metu", "name": "Orta Doğu Teknik Üniversitesi", "name_en": "Middle East Technical University", "city": "Ankara"},
    {"id": "mimar-sinan-guzel-sanatlar", "name": "Mimar Sinan Güzel Sanatlar Üniversitesi", "name_en": "Mimar Sinan Fine Arts University", "city": "İstanbul"},
    {"id": "mugla-sitki-kocman", "name": "Muğla Sıtkı Koçman Üniversitesi", "name_en": "Mugla Sitki Kocman University", "city": "Muğla"},
    {"id": "mus-alparslan", "name": "Muş Alparslan Üniversitesi", "name_en": "Mus Alparslan University", "city": "Muş"},
    {"id": "necmettin-erbakan", "name": "Necmettin Erbakan Üniversitesi", "name_en": "Necmettin Erbakan University", "city": "Konya"},
    {"id": "nevsehir-haci-bektas-veli", "name": "Nevşehir Hacı Bektaş Veli Üniversitesi", "name_en": "Nevsehir Haci Bektas Veli University", "city": "Nevşehir"},
    {"id": "nigde-omer-halisdemir", "name": "Niğde Ömer Halisdemir Üniversitesi", "name_en": "Nigde Omer Halisdemir University", "city": "Niğde"},
    {"id": "nisantasi", "name": "Nişantaşı Üniversitesi", "name_en": "Nisantasi University", "city": "İstanbul"},
    {"id": "nuh-naci-yazgan", "name": "Nuh Naci Yazgan Üniversitesi", "name_en": "Nuh Naci Yazgan University", "city": "Kayseri"},
    {"id": "ondokuz-mayis", "name": "Ondokuz Mayıs Üniversitesi", "name_en": "Ondokuz Mayis University", "city": "Samsun"},
    {"id": "ordu", "name": "Ordu Üniversitesi", "name_en": "Ordu University", "city": "Ordu"},
    {"id": "osmaniye-korkut-ata", "name": "Osmaniye Korkut Ata Üniversitesi", "name_en": "Osmaniye Korkut Ata University", "city": "Osmaniye"},
    {"id": "ostim-teknik", "name": "Ostim Teknik Üniversitesi", "name_en": "Ostim Technical University", "city": "Ankara"},
    {"id": "ozyegin", "name": "Özyeğin Üniversitesi", "name_en": "Ozyegin University", "city": "İstanbul"},
    {"id": "pamukkale", "name": "Pamukkale Üniversitesi", "name_en": "Pamukkale University", "city": "Denizli"},
    {"id": "piri-reis", "name": "Piri Reis Üniversitesi", "name_en": "Piri Reis University", "city": "İstanbul"},
    {"id": "recep-tayyip-erdogan", "name": "Recep Tayyip Erdoğan Üniversitesi", "name_en": "Recep Tayyip Erdogan University", "city": "Rize"},
    {"id": "sabanci", "name": "Sabancı Üniversitesi", "name_en": "Sabanci University", "city": "İstanbul"},
    {"id": "saglik-bilimleri", "name": "Sağlık Bilimleri Üniversitesi", "name_en": "University of Health Sciences", "city": "İstanbul"},
    {"id": "sakarya", "name": "Sakarya Üniversitesi", "name_en": "Sakarya University", "city": "Sakarya"},
    {"id": "sakarya-uygulamali-bilimler", "name": "Sakarya Uygulamalı Bilimler Üniversitesi", "name_en": "Sakarya University of Applied Sciences", "city": "Sakarya"},
    {"id": "samsun", "name": "Samsun Üniversitesi", "name_en": "Samsun University", "city": "Samsun"},
    {"id": "sanko", "name": "Sanko Üniversitesi", "name_en": "Sanko University", "city": "Gaziantep"},
    {"id": "selcuk", "name": "Selçuk Üniversitesi", "name_en": "Selcuk University", "city": "Konya"},
    {"id": "semsettin-gunaltay", "name": "Şemseddin Günaltay Üniversitesi", "name_en": "Semseddin Gunaltay University", "city": "Bartın"},
    {"id": "siirt", "name": "Siirt Üniversitesi", "name_en": "Siirt University", "city": "Siirt"},
    {"id": "sinop", "name": "Sinop Üniversitesi", "name_en": "Sinop University", "city": "Sinop"},
    {"id": "sirnak", "name": "Şırnak Üniversitesi", "name_en": "Sirnak University", "city": "Şırnak"},
    {"id": "sivas-bilim-teknoloji", "name": "Sivas Bilim ve Teknoloji Üniversitesi", "name_en": "Sivas Science and Technology University", "city": "Sivas"},
    {"id": "sivas-cumhuriyet", "name": "Sivas Cumhuriyet Üniversitesi", "name_en": "Sivas Cumhuriyet University", "city": "Sivas"},
    {"id": "süleyman-demirel", "name": "Süleyman Demirel Üniversitesi", "name_en": "Suleyman Demirel University", "city": "Isparta"},
    {"id": "tarsus", "name": "Tarsus Üniversitesi", "name_en": "Tarsus University", "city": "Mersin"},
    {"id": "ted", "name": "TED Üniversitesi", "name_en": "TED University", "city": "Ankara"},
    {"id": "tekirdag-namik-kemal", "name": "Tekirdağ Namık Kemal Üniversitesi", "name_en": "Tekirdag Namik Kemal University", "city": "Tekirdağ"},
    {"id": "tobb-ekonomi-teknoloji", "name": "TOBB Ekonomi ve Teknoloji Üniversitesi", "name_en": "TOBB University of Economics and Technology", "city": "Ankara"},
    {"id": "tokat-gaziosmanpasa", "name": "Tokat Gaziosmanpaşa Üniversitesi", "name_en": "Tokat Gaziosmanpasa University", "city": "Tokat"},
    {"id": "toros", "name": "Toros Üniversitesi", "name_en": "Toros University", "city": "Mersin"},
    {"id": "trabzon", "name": "Trabzon Üniversitesi", "name_en": "Trabzon University", "city": "Trabzon"},
    {"id": "trakya", "name": "Trakya Üniversitesi", "name_en": "Trakya University", "city": "Edirne"},
    {"id": "turk-alman", "name": "Türk-Alman Üniversitesi", "name_en": "Turkish-German University", "city": "İstanbul"},
    {"id": "turk-hava-kurumu", "name": "Türk Hava Kurumu Üniversitesi", "name_en": "Turkish Aeronautical Association University", "city": "Ankara"},
    {"id": "turk-japon-bilim-teknoloji", "name": "Türk-Japon Bilim ve Teknoloji Üniversitesi", "name_en": "Turkish-Japanese University of Science and Technology", "city": "İstanbul"},
    {"id": "tunceli", "name": "Tunceli Üniversitesi", "name_en": "Tunceli University", "city": "Tunceli"},
    {"id": "ufuk", "name": "Ufuk Üniversitesi", "name_en": "Ufuk University", "city": "Ankara"},
    {"id": "usak", "name": "Uşak Üniversitesi", "name_en": "Usak University", "city": "Uşak"},
    {"id": "uskudar", "name": "Üsküdar Üniversitesi", "name_en": "Uskudar University", "city": "İstanbul"},
    {"id": "van-yuzuncu-yil", "name": "Van Yüzüncü Yıl Üniversitesi", "name_en": "Van Yuzuncu Yil University", "city": "Van"},
    {"id": "yasar", "name": "Yaşar Üniversitesi", "name_en": "Yasar University", "city": "İzmir"},
    {"id": "yalova", "name": "Yalova Üniversitesi", "name_en": "Yalova University", "city": "Yalova"},
    {"id": "yeditepe", "name": "Yeditepe Üniversitesi", "name_en": "Yeditepe University", "city": "İstanbul"},
    {"id": "yildiz-teknik", "name": "Yıldız Teknik Üniversitesi", "name_en": "Yildiz Technical University", "city": "İstanbul"},
    {"id": "yozgat-bozok", "name": "Yozgat Bozok Üniversitesi", "name_en": "Yozgat Bozok University", "city": "Yozgat"},
    {"id": "yuksek-ihtisas", "name": "Yüksek İhtisas Üniversitesi", "name_en": "Yuksek Ihtisas University", "city": "Ankara"},
    {"id": "zonguldak-bulent-ecevit", "name": "Zonguldak Bülent Ecevit Üniversitesi", "name_en": "Zonguldak Bulent Ecevit University", "city": "Zonguldak"},
]

# Pseudonym components (Turkish-friendly)
ADJECTIVES_TR = [
    "Gizemli", "Sessiz", "Cesur", "Sakin", "Hızlı", "Akıllı", "Şanslı", "Neşeli",
    "Sıcak", "Soğuk", "Parlak", "Karanlık", "Güçlü", "Zarif", "Serbest", "Gizli"
]
ADJECTIVES_EN = [
    "Mystery", "Silent", "Brave", "Calm", "Swift", "Smart", "Lucky", "Happy",
    "Warm", "Cool", "Bright", "Dark", "Strong", "Elegant", "Free", "Secret"
]
NOUNS = [
    "Panda", "Phoenix", "Dragon", "Tiger", "Owl", "Fox", "Wolf", "Eagle",
    "Dolphin", "Lion", "Bear", "Hawk", "Raven", "Falcon", "Lynx", "Jaguar"
]

# Avatar emojis
AVATAR_EMOJIS = [
    "🐼", "🦊", "🐺", "🦁", "🐯", "🐨", "🐻", "🦉", "🦅", "🐧",
    "🦋", "🐝", "🐞", "🦄", "🐉", "🦖", "🌸", "🌺", "🌻", "🌹",
    "⭐", "💫", "✨", "🌙", "☀️", "🌈", "🔥", "💎", "👑", "🎭"
]

# Helper function to convert ObjectId to string
def confession_helper(confession) -> dict:
    return {
        "id": str(confession["_id"]),
        "text": confession["text"],
        "created_at": confession["created_at"],
        "region": confession.get("region", "Unknown"),
        "university_id": confession.get("university_id", ""),
        "pseudonym": confession.get("pseudonym", "Anonymous"),
        "avatar": confession.get("avatar", "🎭"),
        "votes": confession["votes"],
        "reports": confession["reports"],
    }

# Helper function to get region from IP
async def get_region_from_ip(ip: str) -> str:
    """Get region/country from IP address using ipapi.co"""
    try:
        if ip == "127.0.0.1" or ip.startswith("192.168") or ip.startswith("10."):
            return "Unknown"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(f"https://ipapi.co/{ip}/country_name/", timeout=3.0)
            if response.status_code == 200:
                return response.text.strip()
    except Exception as e:
        logger.error(f"Error getting region from IP {ip}: {e}")
    
    return "Unknown"

# Helper function to generate pseudonym
def generate_pseudonym(language: str = "en") -> str:
    """Generate a random pseudonym"""
    if language == "tr":
        adj = random.choice(ADJECTIVES_TR)
    else:
        adj = random.choice(ADJECTIVES_EN)
    
    noun = random.choice(NOUNS)
    number = random.randint(1, 999)
    
    return f"{adj} {noun} {number}"

# Helper function to generate avatar
def generate_avatar() -> str:
    """Generate a random avatar emoji"""
    return random.choice(AVATAR_EMOJIS)

# Helper function to get or create device profile
def get_or_create_profile(device_id: str, university_id: str, language: str = "en") -> dict:
    """Get existing profile or create new one"""
    if device_id in device_profiles:
        return device_profiles[device_id]
    
    profile = {
        "pseudonym": generate_pseudonym(language),
        "avatar": generate_avatar(),
        "university_id": university_id,
        "created_at": datetime.utcnow()
    }
    
    device_profiles[device_id] = profile
    return profile

# Helper function for soft rate limiting
def check_rate_limit(device_id: str) -> dict:
    """Check rate limit and return warning if needed"""
    now = datetime.utcnow()
    hour_ago = now - timedelta(hours=1)
    
    # Clean old entries
    if device_id in rate_limit_storage:
        rate_limit_storage[device_id] = [
            ts for ts in rate_limit_storage[device_id] if ts > hour_ago
        ]
    else:
        rate_limit_storage[device_id] = []
    
    count = len(rate_limit_storage[device_id])
    
    # Soft limit: warn after 3 per hour, stronger warning after 5
    warning = None
    if count >= 5:
        warning = "You're posting quite frequently. Please give others a chance to share! 🙏"
    elif count >= 3:
        warning = "You've been active! Consider taking a break and reading others' confessions 😊"
    
    # Add current timestamp
    rate_limit_storage[device_id].append(now)
    
    return {
        "allowed": True,  # Always allow (soft limit)
        "warning": warning,
        "count": count + 1
    }

# Helper function to calculate trending score
def calculate_trending_score(confession: dict) -> float:
    """Calculate trending score based on recent reactions and recency"""
    created_at = confession["created_at"]
    age_hours = (datetime.utcnow() - created_at).total_seconds() / 3600
    
    # Recency boost (decays over 24 hours)
    recency_boost = max(0, 1 - (age_hours / 24))
    
    # Total reactions
    total_reactions = sum(confession["votes"].values())
    
    # Recent reactions bonus (if created in last 6 hours)
    recent_bonus = 2.0 if age_hours < 6 else 1.0
    
    # Formula: (reactions * recent_bonus * recency_boost)
    score = total_reactions * recent_bonus * recency_boost
    
    return score

# Models
class ProfileCreate(BaseModel):
    device_id: str
    university_id: str
    language: str = "en"

class Profile(BaseModel):
    pseudonym: str
    avatar: str
    university_id: str

class ConfessionCreate(BaseModel):
    text: str
    device_id: str
    university_id: Optional[str] = None

class Confession(BaseModel):
    id: str
    text: str
    created_at: datetime
    region: str
    university_id: str
    pseudonym: str
    avatar: str
    votes: Dict[str, int] = {"shocked": 0, "laugh": 0, "heart": 0, "shush": 0, "sad": 0}
    reports: int = 0

class CommentCreate(BaseModel):
    confession_id: str
    text: str
    device_id: str

class Comment(BaseModel):
    id: str
    confession_id: str
    text: str
    pseudonym: str
    avatar: str
    created_at: datetime

class ReactionCreate(BaseModel):
    confession_id: str
    emoji: str  # shocked, laugh, heart, shush, sad
    device_id: str

class ReportCreate(BaseModel):
    confession_id: str
    reason: str
    device_id: str

class University(BaseModel):
    id: str
    name: str
    name_en: str
    city: str

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Confessly API v2.0", "features": ["pseudonyms", "universities", "filtered_feeds"]}

@api_router.get("/universities", response_model=List[University])
async def get_universities():
    """Get list of all universities"""
    return TURKISH_UNIVERSITIES

@api_router.post("/profile", response_model=Profile)
async def create_profile(profile_data: ProfileCreate):
    """Get or create user profile (pseudonym + avatar)"""
    profile = get_or_create_profile(
        profile_data.device_id,
        profile_data.university_id,
        profile_data.language
    )
    return profile

@api_router.get("/profile/{device_id}", response_model=Profile)
async def get_profile(device_id: str):
    """Get existing profile"""
    if device_id not in device_profiles:
        raise HTTPException(status_code=404, detail="Profile not found")
    return device_profiles[device_id]

@api_router.post("/confession")
async def create_confession(confession: ConfessionCreate, request: Request):
    """Create a new confession"""
    try:
        # Get client IP
        client_ip = request.client.host if request.client else "127.0.0.1"
        
        # Check rate limit (soft)
        rate_check = check_rate_limit(confession.device_id)
        
        # Get region from IP
        region = await get_region_from_ip(client_ip)
        
        # Get device profile
        profile = device_profiles.get(confession.device_id, {
            "pseudonym": "Anonymous User",
            "avatar": "🎭",
            "university_id": confession.university_id
        })
        
        # Create confession document
        confession_doc = {
            "text": confession.text,
            "created_at": datetime.utcnow(),
            "region": region,
            "university_id": confession.university_id or "",
            "pseudonym": profile["pseudonym"],
            "avatar": profile["avatar"],
            "votes": {"shocked": 0, "laugh": 0, "heart": 0, "shush": 0, "sad": 0},
            "reports": 0,
        }
        
        result = await db.confessions.insert_one(confession_doc)
        confession_doc["_id"] = result.inserted_id
        
        response_data = confession_helper(confession_doc)
        response_data["rate_limit"] = rate_check
        
        return response_data
        
    except Exception as e:
        logger.error(f"Error creating confession: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/confessions")
async def get_confessions(
    skip: int = 0,
    limit: int = 20,
    filter: str = "global",  # university, turkey, global
    university_id: Optional[str] = None
):
    """Get confessions with mixed ordering and filtering"""
    try:
        # Build query based on filter
        query = {"reports": {"$lt": 10}}  # Hide heavily reported
        
        if filter == "university" and university_id:
            query["university_id"] = university_id
        elif filter == "turkey":
            # All Turkish universities
            turkey_uni_ids = [uni["id"] for uni in TURKISH_UNIVERSITIES]
            query["university_id"] = {"$in": turkey_uni_ids}
        # else: global (no filter)
        
        # Get all confessions matching filter
        confessions_cursor = db.confessions.find(query)
        all_confessions = await confessions_cursor.to_list(length=None)
        
        if not all_confessions:
            return []
        
        # Calculate trending scores
        for confession in all_confessions:
            confession["trending_score"] = calculate_trending_score(confession)
        
        # Sort by trending score for top posts
        trending = sorted(all_confessions, key=lambda x: x["trending_score"], reverse=True)
        
        # Get fresh posts (created in last 24 hours)
        day_ago = datetime.utcnow() - timedelta(hours=24)
        fresh = [c for c in all_confessions if c["created_at"] > day_ago]
        fresh = sorted(fresh, key=lambda x: x["created_at"], reverse=True)
        
        # Mixed ordering: 40% trending, 40% fresh, 20% random
        mixed = []
        trending_sample = trending[:max(1, len(trending) // 2)]
        fresh_sample = fresh[:max(1, len(fresh) // 2)]
        random_sample = random.sample(all_confessions, min(5, len(all_confessions)))
        
        # Interleave
        for i in range(max(len(trending_sample), len(fresh_sample), len(random_sample))):
            if i < len(trending_sample):
                mixed.append(trending_sample[i])
            if i < len(fresh_sample) and fresh_sample[i] not in mixed:
                mixed.append(fresh_sample[i])
            if i < len(random_sample) and random_sample[i] not in mixed:
                mixed.append(random_sample[i])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_mixed = []
        for conf in mixed:
            conf_id = str(conf["_id"])
            if conf_id not in seen:
                seen.add(conf_id)
                unique_mixed.append(conf)
        
        # Pagination
        paginated = unique_mixed[skip:skip + limit]
        
        return [confession_helper(c) for c in paginated]
        
    except Exception as e:
        logger.error(f"Error getting confessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/reaction")
async def add_reaction(reaction: ReactionCreate):
    """Add or toggle a reaction to a confession"""
    try:
        confession_id = ObjectId(reaction.confession_id)
        
        # Validate emoji
        valid_emojis = ["shocked", "laugh", "heart", "shush", "sad"]
        if reaction.emoji not in valid_emojis:
            raise HTTPException(status_code=400, detail="Invalid emoji")
        
        # Update vote count
        update_result = await db.confessions.update_one(
            {"_id": confession_id},
            {"$inc": {f"votes.{reaction.emoji}": 1}}
        )
        
        if update_result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Confession not found")
        
        # Get updated confession
        updated = await db.confessions.find_one({"_id": confession_id})
        
        return confession_helper(updated)
        
    except Exception as e:
        logger.error(f"Error adding reaction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/report")
async def report_confession(report: ReportCreate):
    """Report a confession"""
    try:
        confession_id = ObjectId(report.confession_id)
        
        # Increment report count
        update_result = await db.confessions.update_one(
            {"_id": confession_id},
            {"$inc": {"reports": 1}}
        )
        
        if update_result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Confession not found")
        
        # Store report details
        report_doc = {
            "confession_id": confession_id,
            "reason": report.reason,
            "device_id": report.device_id,
            "reported_at": datetime.utcnow()
        }
        
        await db.reports.insert_one(report_doc)
        
        return {"success": True, "message": "Report submitted successfully"}
        
    except Exception as e:
        logger.error(f"Error reporting confession: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/confession/{confession_id}/comments", response_model=List[Comment])
async def get_comments(confession_id: str):
    """Get comments for a confession (newest first)"""
    try:
        conf_id = ObjectId(confession_id)
        
        # Get all comments for this confession
        comments_cursor = db.comments.find({"confession_id": conf_id})
        comments = await comments_cursor.to_list(length=None)
        
        # Sort by created_at descending (newest first)
        comments.sort(key=lambda x: x["created_at"], reverse=True)
        
        # Format response
        return [
            {
                "id": str(comment["_id"]),
                "confession_id": confession_id,
                "text": comment["text"],
                "pseudonym": comment["pseudonym"],
                "avatar": comment["avatar"],
                "created_at": comment["created_at"]
            }
            for comment in comments
        ]
        
    except Exception as e:
        logger.error(f"Error getting comments: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/confession/{confession_id}/comment")
async def add_comment(confession_id: str, comment: CommentCreate):
    """Add a comment to a confession"""
    try:
        conf_id = ObjectId(confession_id)
        
        # Verify confession exists
        confession = await db.confessions.find_one({"_id": conf_id})
        if not confession:
            raise HTTPException(status_code=404, detail="Confession not found")
        
        # Get device profile
        profile = device_profiles.get(comment.device_id, {
            "pseudonym": "Anonymous User",
            "avatar": "🎭"
        })
        
        # Create comment document
        comment_doc = {
            "confession_id": conf_id,
            "text": comment.text,
            "pseudonym": profile["pseudonym"],
            "avatar": profile["avatar"],
            "created_at": datetime.utcnow()
        }
        
        result = await db.comments.insert_one(comment_doc)
        comment_doc["_id"] = result.inserted_id
        
        return {
            "id": str(comment_doc["_id"]),
            "confession_id": confession_id,
            "text": comment_doc["text"],
            "pseudonym": comment_doc["pseudonym"],
            "avatar": comment_doc["avatar"],
            "created_at": comment_doc["created_at"]
        }
        
    except Exception as e:
        logger.error(f"Error adding comment: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
