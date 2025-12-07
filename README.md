# Лабораторная работа №3 — Docker, SELinux, docker-compose, GitLab

Цель: развернуть приложение (API + БД + nginx) и GitLab в Docker, не выключая SELinux, с Dockerfile для приложения, docker-compose для стека `nginx + приложение + БД` и отдельным docker-compose для GitLab, с доступом к сервисам по **HTTPS** и вынесенными паролями/ключами в **docker secrets**.

---

## 1.

1. **Репозиторий GitHub**, в котором есть:
   - `app/Dockerfile` — Dockerfile приложения;
   - `docker-compose.app.yml` — стек nginx + app + db;
   - `gitlab/docker-compose.gitlab.yml` — стек GitLab;
   - конфиги nginx: `nginx/nginx.conf`, `gitlab/nginx/nginx.conf`;
   - этот `README.md`.

2. **GitLab по HTTPS**
   Проверка (на стороне преподавателя):

   ```bash
   cd lab3-docker/gitlab
   sudo docker compose -f docker-compose.gitlab.yml up -d
   curl -k -I https://gitlab.local:9443
Ожидается HTTP-ответ (обычно 302 Found или 200 OK).

Приложение: запись в БД по API + проверка в БД

bash
Копировать код
cd lab3-docker
sudo docker compose -f docker-compose.app.yml up -d

curl -k https://app.local:8443/health
# -> ok

curl -k -X POST "https://app.local:8443/items" \
  -H "Content-Type: application/json" \
  -d '{"name":"test-from-lab"}'

sudo docker exec -it lab3_db \
  psql -U appuser -d appdb -c "SELECT * FROM items;"
В таблице items должны появляться строки test-from-lab.

2. Структура репозитория
lab3-docker/
├── app/
│   ├── app.py               # Flask API (POST /items, GET /health)
│   ├── requirements.txt     # Зависимости Python
│   └── Dockerfile           # Dockerfile приложения (с комментариями)
├── db/
│   └── init.sql             # Создание таблицы items
├── nginx/
│   └── nginx.conf           # nginx для приложения (HTTPS + proxy_pass)
├── gitlab/
│   ├── docker-compose.gitlab.yml  # GitLab + nginx-прокси
│   └── nginx/
│       └── nginx.conf       # nginx-прокси для GitLab
├── gitlab-ssl/
│   ├── gitlab.local.crt     # Сертификат GitLab (внутренний nginx)
│   └── gitlab.local.key     # Ключ GitLab
├── secrets/                 # Локальные секреты (НЕ коммитятся)
│   ├── db_password.txt      # Пароль БД
│   ├── app.crt              # TLS-сертификат app.local
│   ├── app.key              # TLS-ключ app.local
│   ├── gitlab.crt           # TLS-сертификат gitlab.local
│   └── gitlab.key           # TLS-ключ gitlab.local
├── docker-compose.app.yml   # nginx + app + db (комментированный compose)
├── .gitignore               # исключает secrets/
└── README.md
3. Docker + SELinux

Docker Engine установлен из репозитория Docker.
Проверка, что Docker использует SELinux:

sudo docker info | grep -A3 "Security Options"
# Среди опций есть name=selinux
В compose-файлах для контейнеров, которым нужно читать secrets и сертификаты, используется:
security_opt:
  - label=disable
Это отключает SELinux-метки только внутри контейнера, SELinux в системе остаётся включён.

4. hosts и секреты
4.1. /etc/hosts
echo "127.0.0.1 app.local gitlab.local" | sudo tee -a /etc/hosts
4.2. Подготовка секретов и сертификатов
Выполняется один раз:

cd ~/lab3-docker
mkdir -p secrets gitlab-ssl
echo "SuperStrongPass123!" > secrets/db_password.txt
Сертификаты:

# Приложение (app.local)
openssl req -x509 -nodes -days 365 \
  -newkey rsa:2048 \
  -keyout secrets/app.key \
  -out secrets/app.crt \
  -subj "/C=RU/ST=Lab/L=Lab/O=Lab/OU=Dev/CN=app.local"

# GitLab (gitlab.local)
openssl req -x509 -nodes -days 365 \
  -newkey rsa:2048 \
  -keyout secrets/gitlab.key \
  -out secrets/gitlab.crt \
  -subj "/C=RU/ST=Lab/L=Lab/O=Lab/OU=Dev/CN=gitlab.local"

cp secrets/gitlab.crt gitlab-ssl/gitlab.local.crt
cp secrets/gitlab.key gitlab-ssl/gitlab.local.key
Эти файлы подключаются как docker secrets в compose-файлах.

5. Запуск стека приложения (nginx + app + db)
cd ~/lab3-docker

sudo docker compose -f docker-compose.app.yml down
sudo docker compose -f docker-compose.app.yml up -d

sudo docker compose -f docker-compose.app.yml ps
Проверка:

curl -k https://app.local:8443/health         # -> ok

curl -k -X POST "https://app.local:8443/items" \
  -H "Content-Type: application/json" \
  -d '{"name":"test-from-lab"}'

sudo docker exec -it lab3_db \
  psql -U appuser -d appdb -c "SELECT * FROM items;"
6. Запуск стека GitLab (gitlab + nginx-прокси)

cd ~/lab3-docker/gitlab

sudo docker compose -f docker-compose.gitlab.yml down
sudo docker compose -f docker-compose.gitlab.yml up -d

sudo docker compose -f docker-compose.gitlab.yml ps
Проверка HTTPS:

curl -k -I https://gitlab.local:9443
# ожидается HTTP-ответ (200 или 30x)
