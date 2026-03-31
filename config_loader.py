# config_loader.py
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any, List

# Загружаем .env файл
load_dotenv()

class Config:
    """Класс для загрузки и хранения конфигурации"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self.load_config()
    
    def load_config(self):
        """Загрузка конфигурации из YAML и .env"""
        # Загружаем YAML
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
        
        # Переопределяем значения из .env
        self._override_from_env()
    
    def _override_from_env(self):
        """Переопределение значений из переменных окружения"""
        # Database конфигурация
        if 'database' in self._config:
            if os.getenv('DB_HOST'):
                self._config['database']['host'] = os.getenv('DB_HOST')
            if os.getenv('DB_PORT'):
                self._config['database']['port'] = int(os.getenv('DB_PORT'))
            if os.getenv('DB_NAME'):
                self._config['database']['name'] = os.getenv('DB_NAME')
            if os.getenv('DB_USER'):
                self._config['database']['user'] = os.getenv('DB_USER')
            if os.getenv('DB_PASSWORD'):
                self._config['database']['password'] = os.getenv('DB_PASSWORD')
        
        # Logging уровень
        if os.getenv('LOG_LEVEL'):
            if 'logging' in self._config:
                self._config['logging']['level'] = os.getenv('LOG_LEVEL')
    
    @property
    def database_url(self) -> str:
        """Формирование URL для подключения к БД"""
        db = self._config.get('database', {})
        return f"postgresql+psycopg2://{db['user']}:{db['password']}@{db['host']}:{db['port']}/{db['name']}"
    
    @property
    def hh_search(self) -> Dict[str, Any]:
        return self._config.get('hh_search', {})
    
    @property
    def retry(self) -> Dict[str, Any]:
        return self._config.get('retry', {})
    
    @property
    def logging_config(self) -> Dict[str, Any]:
        return self._config.get('logging', {})
    
    @property
    def headers(self) -> Dict[str, str]:
        return {"User-Agent": self._config.get('headers', {}).get('user_agent', '')}
    
    @property
    def companies(self) -> List[str]:
        return self._config.get('companies', [])
    
    def get(self, key: str, default=None):
        """Получение значения по ключу"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default

# Создаем глобальный экземпляр конфигурации
config = Config()