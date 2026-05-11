"""
fixtures/browser_fixture.py

WebDriver creation and management
Auto-detects Selenium Grid and switches between local and remote execution
"""

import requests
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver

from config.environment import config
from utils.logger import get_logger

logger = get_logger(__name__)

# Selenium Grid configuration
SELENIUM_GRID_URL = "http://localhost:4444"
SELENIUM_GRID_TIMEOUT = 5  # seconds


def is_selenium_grid_running() -> bool:
    """
    Check if Selenium Grid is running
    
    Makes HTTP request to Selenium Hub health check endpoint
    
    Returns:
        True if grid is running, False otherwise
    """
    try:
        response = requests.get(
            f"{SELENIUM_GRID_URL}/status",
            timeout=SELENIUM_GRID_TIMEOUT
        )
        is_running = response.status_code == 200
        
        if is_running:
            logger.info(
                f"✓ Selenium Grid detected at {SELENIUM_GRID_URL}"
            )
        else:
            logger.info(
                f"✗ Selenium Grid not responding (status: {response.status_code})"
            )
        
        return is_running
    
    except requests.ConnectionError:
        logger.info(
            f"✗ Selenium Grid not available at {SELENIUM_GRID_URL}"
        )
        return False
    
    except requests.Timeout:
        logger.info(
            f"✗ Selenium Grid connection timeout at {SELENIUM_GRID_URL}"
        )
        return False
    
    except Exception as e:
        logger.warning(
            f"✗ Error checking Selenium Grid: {e}"
        )
        return False


def create_driver(
    browser_name: str = "chrome"
) -> WebDriver:
    """
    Create browser driver dynamically.
    
    Auto-detects Selenium Grid:
    - If running: Remote execution (grid)
    - If not running: Local execution
    
    Args:
        browser_name: "chrome" or "firefox"
    
    Returns:
        WebDriver instance
    """

    logger.info(
        f"Launching browser: {browser_name}"
    )

    browser_name = browser_name.lower()

    # Auto-detect Selenium Grid
    grid_running = is_selenium_grid_running()
    is_remote = grid_running
    execution_type = "REMOTE (Selenium Grid)" if is_remote else "LOCAL"

    logger.info(
        f"Execution mode: {execution_type}"
    )

    # ==================================================
    # CHROME CONFIGURATION
    # ==================================================

    if browser_name == "chrome":

        options = webdriver.ChromeOptions()

        # Always use headless for remote (grid), 
        # or use config setting for local
        is_headless = is_remote or config.browser.headless

        if is_headless:

            options.add_argument("--headless=new")
            options.add_argument("--disable-save-password-bubble")
            options.add_argument("--disable-notifications")
            options.add_argument("--disable-popup-blocking")
            options.add_argument("--disable-infobars")
            options.add_argument("--disable-extensions")
            options.add_argument("--window-size=1920,1080")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-features=TranslateUI")
            options.add_argument("--disable-session-crashed-bubble")
            options.add_argument("--disable-hang-monitor")
            options.add_argument("--disable-sync")
            options.add_argument("--no-first-run")
            options.add_argument("--ignore-certificate-errors")
            options.add_argument("--log-level=3")

            logger.info("Headless mode: ENABLED")

        else:

            logger.info("Headless mode: DISABLED (local GUI mode)")

        # Remote execution (Selenium Grid)
        if is_remote:

            logger.info(
                f"Connecting to Selenium Grid at {SELENIUM_GRID_URL}"
            )

            try:

                driver = webdriver.Remote(
                    command_executor=SELENIUM_GRID_URL,
                    options=options
                )

                logger.info(
                    "✓ Connected to Selenium Grid successfully"
                )

            except Exception as e:

                logger.error(
                    f"Failed to connect to Selenium Grid: {e}"
                )

                logger.info(
                    "Falling back to local execution"
                )

                driver = webdriver.Chrome(
                    options=options
                )

        # Local execution
        else:

            logger.info("Starting local Chrome browser")

            driver = webdriver.Chrome(
                options=options
            )

    # ==================================================
    # FIREFOX CONFIGURATION
    # ==================================================

    elif browser_name == "firefox":

        options = webdriver.FirefoxOptions()

        # Always use headless for remote (grid),
        # or use config setting for local
        is_headless = is_remote or config.browser.headless

        if is_headless:

            options.add_argument("--headless")
            logger.info("Headless mode: ENABLED")

        else:

            logger.info("Headless mode: DISABLED (local GUI mode)")

        options.add_argument("--width=1920")
        options.add_argument("--height=1080")

        # Remote execution (Selenium Grid)
        if is_remote:

            logger.info(
                f"Connecting to Selenium Grid at {SELENIUM_GRID_URL}"
            )

            try:

                driver = webdriver.Remote(
                    command_executor=SELENIUM_GRID_URL,
                    options=options
                )

                logger.info(
                    "✓ Connected to Selenium Grid successfully"
                )

            except Exception as e:

                logger.error(
                    f"Failed to connect to Selenium Grid: {e}"
                )

                logger.info(
                    "Falling back to local execution"
                )

                driver = webdriver.Firefox(
                    options=options
                )

        # Local execution
        else:

            logger.info("Starting local Firefox browser")

            driver = webdriver.Firefox(
                options=options
            )

    # ==================================================
    # UNSUPPORTED BROWSER
    # ==================================================

    else:

        raise ValueError(
            f"Unsupported browser: {browser_name}"
        )

    logger.info(
        f"✓ {browser_name} browser launched successfully"
    )

    return driver


def quit_driver(driver: WebDriver) -> None:
    """
    Close browser safely.
    
    Args:
        driver: WebDriver instance to close
    """

    if driver:

        logger.info("Closing browser")

        try:

            driver.close()

        except Exception as e:

            logger.warning(
                f"Driver close failed: {e}"
            )

        try:

            driver.quit()

            logger.info(
                "✓ Browser closed successfully"
            )

        except Exception as e:

            logger.warning(
                f"Driver quit failed: {e}"
            )