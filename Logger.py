import logging
import logging.handlers
import os
import re
import json


class Logger:
    """
    Logger Class - Centralized logging for self-healing framework.
    Supports multiple log levels, file output, and structured logging.
    """

    def __init__(self, options=None):
        if options is None:
            options = {}

        self.options = {
            "level": os.environ.get('LOG_LEVEL', 'INFO').upper(),
            "enable_file_logging": True,
            "log_dir": './logs',
            "max_files": 5,
            "max_size": '10MB',
            **options
        }

        self.logger = self._create_logger()

    def _create_logger(self):
        """
        Creates and configures the Python logging instance.
        """
        # Ensure log directory exists
        if self.options["enable_file_logging"]:
            self._ensure_log_directory()

        logger = logging.getLogger(__name__)
        logger.setLevel(self.options["level"])
        logger.propagate = False  # Prevent logs from bubbling up to the root logger

        # Console Handler with custom colorized format
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s]: %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

        # Custom format for rich console output (manual colorization)
        class ColorFormatter(logging.Formatter):
            COLORS = {
                'WARNING': '\033[93m',  # Yellow
                'INFO': '\033[94m',  # Blue
                'DEBUG': '\033[92m',  # Green
                'ERROR': '\033[91m',  # Red
                'CRITICAL': '\033[91m',  # Red
                'RESET': '\033[0m'
            }

            def format(self, record):
                levelname = record.levelname
                color = self.COLORS.get(levelname, self.COLORS['RESET'])

                # Format message and any additional metadata
                meta = record.__dict__.get('meta', {})
                meta_str = json.dumps(meta) if meta else ''

                # Set a custom message property to include metadata
                record.custom_message = f"{record.msg} {meta_str}".strip()

                # Standard formatting with custom message
                formatted_record = super().format(record)
                return f"{color}{formatted_record}{self.COLORS['RESET']}"

        # Override console handler with colorized formatter
        console_handler.setFormatter(ColorFormatter(
            '%(asctime)s [%(levelname)s]: %(custom_message)s'
        ))

        # File Handlers for error and combined logs
        if self.options["enable_file_logging"]:
            log_dir = self.options["log_dir"]
            max_bytes = self._parse_size(self.options["max_size"])
            max_files = self.options["max_files"]

            # Error log file handler
            error_file_handler = logging.handlers.RotatingFileHandler(
                os.path.join(log_dir, 'error.log'),
                maxBytes=max_bytes,
                backupCount=max_files
            )
            error_file_handler.setLevel(logging.ERROR)
            error_file_handler.setFormatter(logging.Formatter(
                json.dumps({
                    'timestamp': '%(asctime)s',
                    'level': '%(levelname)s',
                    'message': '%(message)s'
                })
            ))
            logger.addHandler(error_file_handler)

            # Combined log file handler
            combined_file_handler = logging.handlers.RotatingFileHandler(
                os.path.join(log_dir, 'combined.log'),
                maxBytes=max_bytes,
                backupCount=max_files
            )
            combined_file_handler.setFormatter(logging.Formatter(
                json.dumps({
                    'timestamp': '%(asctime)s',
                    'level': '%(levelname)s',
                    'message': '%(message)s'
                })
            ))
            logger.addHandler(combined_file_handler)

        return logger

    def _ensure_log_directory(self):
        """
        Ensures the log directory exists.
        """
        try:
            os.makedirs(self.options["log_dir"], exist_ok=True)
        except OSError as e:
            print(f'Failed to create log directory: {e}')

    def _parse_size(self, size_str):
        """
        Parses a size string (e.g., '10MB') into bytes.
        """
        units = {'B': 1, 'KB': 1024, 'MB': 1024 * 1024, 'GB': 1024 * 1024 * 1024}
        match = re.match(r'(\d+(?:\.\d+)?)\s*([BKMGT]?B)', size_str, re.IGNORECASE)

        if match:
            value = float(match.group(1))
            unit = match.group(2).upper()
            return int(value * units[unit])

        return 10 * 1024 * 1024  # Default 10MB

    def info(self, message, meta=None):
        if meta is None:
            meta = {}
        self.logger.info(message, extra={'meta': meta})

    def warn(self, message, meta=None):
        if meta is None:
            meta = {}
        self.logger.warning(message, extra={'meta': meta})

    def error(self, message, meta=None):
        if meta is None:
            meta = {}
        self.logger.error(message, extra={'meta': meta})

    def debug(self, message, meta=None):
        if meta is None:
            meta = {}
        self.logger.debug(message, extra={'meta': meta})

    def test_start(self, test_name, test_type='ui'):
        self.info(f"Test started: {test_name}", {
            "test_type": test_type,
            "event": "test_start"
        })

    def test_end(self, test_name, success, duration, meta=None):
        if meta is None:
            meta = {}
        self.info(f"Test completed: {test_name}", {
            "success": success,
            "duration": f"{duration}ms",
            "event": "test_end",
            **meta
        })

    def healing_attempt(self, error, strategy, attempt, meta=None):
        if meta is None:
            meta = {}
        self.info(f"Healing attempt {attempt}: {strategy}", {
            "error": str(error),
            "strategy": strategy,
            "attempt": attempt,
            "event": "healing_attempt",
            **meta
        })

    def healing_success(self, strategy, duration, meta=None):
        if meta is None:
            meta = {}
        self.info(f"Healing successful: {strategy}", {
            "strategy": strategy,
            "duration": f"{duration}ms",
            "event": "healing_success",
            **meta
        })

    def healing_failure(self, strategy, error, attempts, meta=None):
        if meta is None:
            meta = {}
        self.error(f"Healing failed: {strategy}", {
            "strategy": strategy,
            "error": str(error),
            "attempts": attempts,
            "event": "healing_failure",
            **meta
        })

    def ai_analysis(self, analysis_type, result, meta=None):
        if meta is None:
            meta = {}
        self.debug(f"AI Analysis: {analysis_type}", {
            "analysis_type": analysis_type,
            "result": result,
            "event": "ai_analysis",
            **meta
        })

    def performance(self, operation, duration, meta=None):
        if meta is None:
            meta = {}
        self.info(f"Performance: {operation}", {
            "operation": operation,
            "duration": f"{duration}ms",
            "event": "performance",
            **meta
        })

    def child(self, context):
        return {
            "info": lambda message, meta={}: self.info(message, {**context, **meta}),
            "warn": lambda message, meta={}: self.warn(message, {**context, **meta}),
            "error": lambda message, meta={}: self.error(message, {**context, **meta}),
            "debug": lambda message, meta={}: self.debug(message, {**context, **meta}),
            "test_start": lambda test_name, test_type='ui': self.test_start(test_name, test_type),
            "test_end": lambda test_name, success, duration, meta={}: self.test_end(test_name, success, duration,
                                                                                    {**context, **meta}),
            "healing_attempt": lambda error, strategy, attempt, meta={}: self.healing_attempt(error, strategy, attempt,
                                                                                              {**context, **meta}),
            "healing_success": lambda strategy, duration, meta={}: self.healing_success(strategy, duration,
                                                                                        {**context, **meta}),
            "healing_failure": lambda strategy, error, attempts, meta={}: self.healing_failure(strategy, error,
                                                                                               attempts,
                                                                                               {**context, **meta}),
            "ai_analysis": lambda analysis_type, result, meta={}: self.ai_analysis(analysis_type, result,
                                                                                   {**context, **meta}),
            "performance": lambda operation, duration, meta={}: self.performance(operation, duration,
                                                                                 {**context, **meta})
        }

    def get_stats(self):
        return {
            "level": self.options["level"],
            "log_dir": self.options["log_dir"],
            "max_files": self.options["max_files"],
            "max_size": self.options["max_size"]
        }