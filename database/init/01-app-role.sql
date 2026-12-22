\getenv app_password APP_DB_PASSWORD

CREATE ROLE ecommerce_user
    LOGIN
    PASSWORD :'app_password'
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION;

ALTER DATABASE ecommerce_db OWNER TO ecommerce_user;

GRANT USAGE, CREATE ON SCHEMA public TO ecommerce_user;