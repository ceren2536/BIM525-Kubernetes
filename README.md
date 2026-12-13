# BIM525-Kubernetes
Kubernetes Tabanlı Bulut Ortamlarında Pod Sayısının Uygulama Performansı Üzerindeki Etkisinin Deneysel Analizi

Experimental Analysis of the Impact of Pod Replica Count on Application Performance in Kubernetes-Based Cloud Environments

Yazar: Ceren Demir
Kurum: Ankara Bilim Üniversitesi — Bilgisayar Mühendisliği Yüksek Lisans Programı
Ders: BIM525 — Bulut Bilişim Mimarisi

1. Amaç ve kapsam

Bu çalışma, Kubernetes üzerinde çalışan CPU ağırlıklı bir web uygulamasında Pod replika sayısının yanıt süresi, işleme kapasitesi, hata oranı ve kaynak kullanımı üzerindeki etkisini deneysel olarak incelemektedir. Deney tasarımı, tek düğümlü Minikube ortamında sabit replika sayılarını karşılaştırmaktadır. Otomatik ölçeklendirme (HPA) kapsam dışındadır.

2. Deney tasarımı

|Parametre                 |Bildiride tanımlanan değer               |
|--------------------------|-----------------------------------------|
|Küme                      |Tek düğümlü Minikube                     |
|Uygulama                  |Python / Flask / Gunicorn                |
|HTTP uç noktası           |`/work`                                  |
|İş yükü                   |İstek başına 20.000 ardışık SHA-256 özeti|
|Replika sayısı            |1, 2 ve 3                                |
|Yük aracı                 |Locust                                   |
|Eşzamanlı kullanıcı       |50                                       |
|Isınma / ölçüm süresi     |30 / 120 saniye                          |
|Tekrar sayısı             |Her senaryo için 3                       |
|Pod CPU isteği / sınırı   |250m / 500m                              |
|Pod bellek isteği / sınırı|128Mi / 256Mi                            |
|Pod başına eşzamanlılık   |1 işçi, 1 iş parçacığı                   |

3. Depo yapısı

BIM525-Kubernetes/

├── analysis/

│   ├── analyze.py

│   └── plot_results.py

├── app/

│   ├── app.py

│   ├── Dockerfile

│   └── requirements.txt

├── k8s/

│   ├── deployment.yaml

│   └── service.yaml

├── loadtest/

│   └── locustfile.py

├── scripts/

│   ├── collect_env.py

│   ├── run_experiment.py

│   └── verify_balancing.py

└── README.md

|Klasör     |Açıklama                                                                      |
|-----------|------------------------------------------------------------------------------|
|`app/`     |HTTP uygulaması, konteyner imajı yapılandırması ve Python bağımlılıkları      |
|`k8s/`     |Kubernetes Deployment ve Service yapılandırmaları                             |
|`loadtest/`|Locust yük testi senaryosu                                                    |
|`scripts/` |Ortam bilgilerini toplama, deney yürütme ve yük dağılımını doğrulama betikleri|
|`analysis/`|Deney verilerini analiz etme ve grafik oluşturma betikleri                    |

4. Gereksinimler ve deneyin yeniden yürütülmesi

Deney ortamı için Python, Docker, Minikube, kubectl, Locust ve Kubernetes metrics-server gereklidir. Bildiri taslağında uygulama bileşenleri Python 3.12, Flask 3.1.3 ve Gunicorn 23.0.0 olarak belirtilmiştir.

Depoyu bilgisayarınıza indirmek için:

git clone https://github.com/ceren2536/BIM525-Kubernetes.git

cd BIM525-Kubernetes

Genel deney akışı:

1. Minikube kümesini başlatın ve metrics-server bileşenini etkinleştirin.

2. app/Dockerfile ile uygulama imajını oluşturun ve kümede erişilebilir hale getirin.

3. k8s/ altındaki yapılandırmaları kullanarak uygulamayı dağıtın.

4. scripts/collect_env.py ile ortam bilgilerini toplayın.

5. loadtest/locustfile.py ve scripts/run_experiment.py ile 1, 2 ve 3 replika senaryolarını yürütün.

6. scripts/verify_balancing.py ile Pod’lar arasındaki yük dağılımını kontrol edin.

7. Üretilen deney verilerini analysis/ altındaki betiklerle analiz edin ve görselleştirin.

Betiği çalıştırmadan önce kaynak kodundaki parametreleri, bağımlılıkları, imaj adını ve erişim adresini kendi ortamınıza göre kontrol edin.

5. Performans metrikleri

● Ortalama ve 95. yüzdelik (p95) yanıt süresi (ms)

● Saniyedeki başarılı istek sayısı (istek/sn)

● Hata oranı (%)

● Toplam ve Pod başına CPU (mCPU) ve bellek (MiB) kullanımı

● Ölçekleme hızlanması: S(p) = X(p) / X(1)

● Ölçekleme verimliliği: E(p) = S(p) / p

Burada p replika sayısını, X(p) ise ilgili senaryodaki saniyelik başarılı istek sayısını ifade eder.

6. Kısıtlar

Tek düğümlü yerel küme, sentetik CPU ağırlıklı iş yükü, yük üreteci ile kümenin aynı fiziksel makineyi paylaşması ve sınırlı tekrar sayısı, bulguların çok düğümlü üretim ortamlarına doğrudan genellenmesini sınırlar.

7. Akademik bildiri ve kaynak kodları

Bu depo, BIM525 dersi kapsamında hazırlanan IEEE formatındaki bildirinin deneysel yöntemini destekleyen kaynak kodlarını ve yapılandırma dosyalarını içermektedir. 

Depo adresi: https://github.com/ceren2536/BIM525-Kubernetes
