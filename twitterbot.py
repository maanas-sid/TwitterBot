from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random
import logging
from datetime import datetime
import json
import os

class TwitterMarketingBot:
    """
    A sophisticated Twitter bot for digital marketing automation.
    Features include: login, like tweets, follow users, tweet posting, and analytics collection.
    """
    
    def __init__(self, username, password, headless=False):
        """
        Initialize the Twitter bot with credentials and configuration
        
        Args:
            username (str): Twitter username/email
            password (str): Twitter password
            headless (bool): Run browser in headless mode if True
        """
        self.username = username
        self.password = password
        self.bot = self._initialize_driver(headless)
        self.logger = self._setup_logger()
        self.actions_log = []
        
    def _initialize_driver(self, headless):
        """Initialize and configure the WebDriver"""
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument('--headless')
        options.set_preference('dom.webdriver.enabled', False)
        options.set_preference('useAutomationExtension', False)
        options.set_preference('general.useragent.override', 
                             'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/83.0.4103.116 Safari/537.36')
        
        service = Service(executable_path='./geckodriver')  # Specify path if needed
        driver = webdriver.Firefox(service=service, options=options)
        driver.set_page_load_timeout(30)
        return driver
    
    def _setup_logger(self):
        """Configure logging for the bot"""
        logger = logging.getLogger('twitter_marketing_bot')
        logger.setLevel(logging.INFO)
        
        # Create handlers
        c_handler = logging.StreamHandler()
        f_handler = logging.FileHandler('twitter_bot.log')
        
        # Create formatters and add it to handlers
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        c_handler.setFormatter(formatter)
        f_handler.setFormatter(formatter)
        
        # Add handlers to the logger
        logger.addHandler(c_handler)
        logger.addHandler(f_handler)
        
        return logger
    
    def _log_action(self, action_type, details):
        """Log an action performed by the bot"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        action = {
            'timestamp': timestamp,
            'action': action_type,
            'details': details
        }
        self.actions_log.append(action)
        self.logger.info(f"{action_type}: {details}")
    
    def save_activity_report(self):
        """Save all bot activities to a JSON file"""
        report = {
            'username': self.username,
            'date': datetime.now().strftime("%Y-%m-%d"),
            'total_actions': len(self.actions_log),
            'actions': self.actions_log
        }
        
        os.makedirs('reports', exist_ok=True)
        filename = f"reports/twitter_bot_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=4)
        
        self.logger.info(f"Activity report saved to {filename}")
        return filename
    
    def login(self):
        """Login to Twitter account"""
        self.logger.info("Attempting to login to Twitter")
        
        try:
            self.bot.get('https://twitter.com/i/flow/login')
            self._log_action('NAVIGATION', 'Accessed Twitter login page')
            
            # Wait for username field and enter credentials
            username_field = WebDriverWait(self.bot, 20).until(
                EC.presence_of_element_located((By.NAME, 'text'))
            )
            username_field.send_keys(self.username)
            username_field.send_keys(Keys.RETURN)
            self._log_action('AUTHENTICATION', 'Entered username')
            
            # Handle possible intermediate screens (e.g., unusual login activity)
            time.sleep(random.uniform(1, 3))
            
            # Wait for password field and enter password
            password_field = WebDriverWait(self.bot, 20).until(
                EC.presence_of_element_located((By.NAME, 'password'))
            )
            password_field.send_keys(self.password)
            password_field.send_keys(Keys.RETURN)
            self._log_action('AUTHENTICATION', 'Entered password and submitted')
            
            # Verify login success
            WebDriverWait(self.bot, 20).until(
                EC.presence_of_element_located((By.XPATH, "//a[@data-testid='AppTabBar_Profile_Link']"))
            )
            self.logger.info("Login successful")
            self._log_action('AUTHENTICATION', 'Login successful')
            return True
            
        except Exception as e:
            self.logger.error(f"Login failed: {str(e)}")
            self._log_action('ERROR', f'Login failed: {str(e)}')
            return False
    
    def like_tweets(self, hashtags, count=10, scrolls=3):
        """
        Like tweets containing specified hashtags
        
        Args:
            hashtags (str or list): Hashtag(s) to search for
            count (int): Maximum number of tweets to like
            scrolls (int): Number of times to scroll the page
        """
        if isinstance(hashtags, list):
            search_query = ' OR '.join(hashtags)
        else:
            search_query = hashtags
            
        self.logger.info(f"Starting to like tweets with hashtag(s): {search_query}")
        self._log_action('ENGAGEMENT', f'Starting to like tweets with hashtag(s): {search_query}')
        
        try:
            self.bot.get(f'https://twitter.com/search?q={search_query}&src=typed_query&f=live')
            self._log_action('NAVIGATION', f'Accessed search page for: {search_query}')
            
            # Wait for tweets to load
            WebDriverWait(self.bot, 20).until(
                EC.presence_of_element_located((By.XPATH, "//article[@data-testid='tweet']"))
            )
            
            liked_count = 0
            last_position = self.bot.execute_script("return window.pageYOffset;")
            
            for _ in range(scrolls):
                # Find all visible tweet like buttons
                like_buttons = self.bot.find_elements(By.XPATH, "//div[@data-testid='like']")
                
                for button in like_buttons:
                    if liked_count >= count:
                        break
                    
                    try:
                        # Scroll to the button
                        self.bot.execute_script("arguments[0].scrollIntoView(true);", button)
                        time.sleep(random.uniform(0.5, 2))
                        
                        # Like the tweet if not already liked
                        if 'unlike' not in button.get_attribute('aria-label').lower():
                            button.click()
                            liked_count += 1
                            self.logger.info(f"Liked tweet {liked_count}/{count}")
                            self._log_action('ENGAGEMENT', 'Liked a tweet')
                            time.sleep(random.uniform(1, 3))
                    except Exception as e:
                        self.logger.warning(f"Could not like tweet: {str(e)}")
                        continue
                
                # Scroll down
                self.bot.execute_script('window.scrollTo(0, document.body.scrollHeight);')
                time.sleep(random.uniform(2, 4))
                
                # Check if we've reached the end of the page
                new_position = self.bot.execute_script("return window.pageYOffset;")
                if new_position == last_position:
                    break
                last_position = new_position
            
            self.logger.info(f"Successfully liked {liked_count} tweets")
            self._log_action('ENGAGEMENT', f'Finished liking {liked_count} tweets')
            return liked_count
            
        except Exception as e:
            self.logger.error(f"Error in like_tweets: {str(e)}")
            self._log_action('ERROR', f'Error in like_tweets: {str(e)}')
            return 0
    
    def follow_users(self, hashtags, count=5):
        """
        Follow users who posted tweets with specified hashtags
        
        Args:
            hashtags (str or list): Hashtag(s) to search for
            count (int): Maximum number of users to follow
        """
        if isinstance(hashtags, list):
            search_query = ' OR '.join(hashtags)
        else:
            search_query = hashtags
            
        self.logger.info(f"Starting to follow users posting with hashtag(s): {search_query}")
        self._log_action('ENGAGEMENT', f'Starting to follow users with hashtag(s): {search_query}')
        
        try:
            self.bot.get(f'https://twitter.com/search?q={search_query}&src=typed_query&f=live')
            self._log_action('NAVIGATION', f'Accessed search page for: {search_query}')
            
            # Wait for tweets to load
            WebDriverWait(self.bot, 20).until(
                EC.presence_of_element_located((By.XPATH, "//article[@data-testid='tweet']"))
            )
            
            followed_count = 0
            last_position = self.bot.execute_script("return window.pageYOffset;")
            
            while followed_count < count:
                # Find all visible user follow buttons
                follow_buttons = self.bot.find_elements(By.XPATH, "//div[@data-testid='follow']")
                
                for button in follow_buttons:
                    if followed_count >= count:
                        break
                    
                    try:
                        # Scroll to the button
                        self.bot.execute_script("arguments[0].scrollIntoView(true);", button)
                        time.sleep(random.uniform(0.5, 2))
                        
                        # Follow the user if not already following
                        if 'following' not in button.get_attribute('aria-label').lower():
                            button.click()
                            followed_count += 1
                            self.logger.info(f"Followed user {followed_count}/{count}")
                            self._log_action('ENGAGEMENT', 'Followed a user')
                            time.sleep(random.uniform(2, 4))
                    except Exception as e:
                        self.logger.warning(f"Could not follow user: {str(e)}")
                        continue
                
                # Scroll down
                self.bot.execute_script('window.scrollTo(0, document.body.scrollHeight);')
                time.sleep(random.uniform(2, 4))
                
                # Check if we've reached the end of the page
                new_position = self.bot.execute_script("return window.pageYOffset;")
                if new_position == last_position:
                    break
                last_position = new_position
            
            self.logger.info(f"Successfully followed {followed_count} users")
            self._log_action('ENGAGEMENT', f'Finished following {followed_count} users')
            return followed_count
            
        except Exception as e:
            self.logger.error(f"Error in follow_users: {str(e)}")
            self._log_action('ERROR', f'Error in follow_users: {str(e)}')
            return 0
    
    def post_tweet(self, content, image_path=None):
        """
        Post a tweet with optional image
        
        Args:
            content (str): Text content of the tweet
            image_path (str, optional): Path to image to attach
        """
        self.logger.info("Attempting to post a tweet")
        self._log_action('CONTENT', 'Attempting to post a tweet')
        
        try:
            self.bot.get('https://twitter.com/compose/tweet')
            self._log_action('NAVIGATION', 'Accessed tweet composition page')
            
            # Wait for tweet box and enter content
            tweet_box = WebDriverWait(self.bot, 20).until(
                EC.presence_of_element_located((By.XPATH, "//div[@data-testid='tweetTextarea_0']"))
            )
            tweet_box.click()
            tweet_box.send_keys(content)
            self._log_action('CONTENT', 'Entered tweet text')
            
            # Add image if provided
            if image_path:
                image_input = self.bot.find_element(By.XPATH, "//input[@data-testid='fileInput']")
                image_input.send_keys(image_path)
                time.sleep(2)  # Wait for image to upload
                self._log_action('CONTENT', 'Attached image to tweet')
            
            # Post the tweet
            tweet_button = self.bot.find_element(By.XPATH, "//div[@data-testid='tweetButton']")
            tweet_button.click()
            
            # Verify tweet was posted
            WebDriverWait(self.bot, 10).until(
                EC.presence_of_element_located((By.XPATH, "//span[contains(text(), 'Your Tweet was sent')]"))
            )
            
            self.logger.info("Tweet posted successfully")
            self._log_action('CONTENT', 'Tweet posted successfully')
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to post tweet: {str(e)}")
            self._log_action('ERROR', f'Failed to post tweet: {str(e)}')
            return False
    
    def close(self):
        """Close the browser and save activity report"""
        self.save_activity_report()
        self.bot.quit()
        self.logger.info("Twitter bot session ended")


if __name__ == "__main__":
    # Example usage
    print("Twitter Marketing Bot - Digital Marketing Automation Tool")
    print("-------------------------------------------------------\n")
    
    # Get user credentials (in a real application, use environment variables or secure input)
    username = input("Enter your Twitter username/email: ")
    password = input("Enter your Twitter password: ")
    
    # Initialize bot
    bot = TwitterMarketingBot(username, password, headless=False)
    
    try:
        # Login
        if not bot.login():
            print("Login failed. Please check your credentials.")
            exit()
        
        print("\nAvailable Actions:")
        print("1. Like tweets by hashtag")
        print("2. Follow users by hashtag")
        print("3. Post a tweet")
        print("4. Run complete marketing campaign")
        
        choice = input("\nSelect an action (1-4): ")
        
        if choice == '1':
            hashtags = input("Enter hashtags to like (comma separated): ").split(',')
            count = int(input("How many tweets to like? "))
            bot.like_tweets(hashtags, count=count)
            
        elif choice == '2':
            hashtags = input("Enter hashtags to find users (comma separated): ").split(',')
            count = int(input("How many users to follow? "))
            bot.follow_users(hashtags, count=count)
            
        elif choice == '3':
            content = input("Enter your tweet content: ")
            image_path = input("Optional: Enter image path (leave blank if none): ")
            if image_path.strip() == '':
                image_path = None
            bot.post_tweet(content, image_path)
            
        elif choice == '4':
            hashtags = input("Enter hashtags for campaign (comma separated): ").split(',')
            tweets_to_like = int(input("How many tweets to like? "))
            users_to_follow = int(input("How many users to follow? "))
            
            print("\nStarting marketing campaign...")
            liked = bot.like_tweets(hashtags, count=tweets_to_like)
            followed = bot.follow_users(hashtags, count=users_to_follow)
            
            print(f"\nCampaign results:")
            print(f"- Liked {liked} tweets")
            print(f"- Followed {followed} users")
            
        else:
            print("Invalid choice.")
        
    except Exception as e:
        print(f"An error occurred: {str(e)}")
    finally:
        bot.close()
        print("\nSession ended. Activity report saved.")