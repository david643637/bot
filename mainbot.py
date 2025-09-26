# Crypto & Image Telegram Bot
# This bot uses the pyTelegramBotAPI library to interact with Telegram.
# It can fetch cryptocurrency prices from the CoinGecko API, send random images from Picsum Photos,
# and generate real AI images from text prompts using the Pollinations.ai service.

# --- Installation ---
# 1. Install the required Python libraries:
#    pip install pyTelegramBotAPI requests

# --- Setup ---
# 1. Create a new bot on Telegram by talking to the 'BotFather'.
# 2. BotFather will give you a unique TOKEN.
# 3. Replace 'YOUR_TELEGRAM_BOT_TOKEN' below with your actual token.

import telebot
import requests
import os
from urllib.parse import quote

# --- Configuration ---
# It's recommended to use environment variables for your token for better security.
# For example, you can set it in your terminal: export TELEGRAM_BOT_TOKEN='your_token_here'
# The code will fall back to a placeholder if the environment variable is not set.
BOT_TOKEN = os.environ.get('7294592757:AAGWOKcF4v059I4gJYVefwFRVOknA8v52j0', '7294592757:AAGWOKcF4v059I4gJYVefwFRVOknA8v52j0')

if BOT_TOKEN == '7294592757:AAGWOKcF4v059I4gJYVefwFRVOknA8v52j0':
    print(
        "Warning: You should replace 'YOUR_TELEGRAM_BOT_TOKEN' with your actual bot token or set the TELEGRAM_BOT_TOKEN environment variable.")

bot = telebot.TeleBot(BOT_TOKEN)


# --- Command Handlers ---

@bot.message_handler(commands=['start', 'help', 'docs'])
def send_docs(message):
    """
    Handles the /start, /help, and /docs commands.
    Sends a welcome message with instructions on how to use the bot.
    """
    welcome_text = (
        "👋 *Welcome to the Crypto & Image Bot!* ✨\n\n"
        "Here are the commands you can use. Just click on an example to try it!\n\n"
        "1️⃣ *Get Crypto Prices* 📈\n"
        "   - To get the price of a crypto, use /price followed by its name.\n"
        "   - *Example:* /price bitcoin\n\n"
        "2️⃣ *Get a Cool Random Image* 🖼️\n"
        "   - To get a random image, use the command /image.\n\n"
        "3️⃣ *Create an Image with AI* 🤖\n"
        "   - To create an image, use /create followed by your idea.\n"
        "   - *Example:* /create a futuristic city at sunset"
    )
    bot.reply_to(message, welcome_text, parse_mode='Markdown')


@bot.message_handler(commands=['price'])
def get_crypto_price(message):
    """
    Handles the /price command.
    Fetches and displays the price of a specified cryptocurrency in USD.
    """
    # Split the message text to get the cryptocurrency name (e.g., "bitcoin")
    command_parts = message.text.split()
    if len(command_parts) < 2:
        bot.reply_to(message, "⚠️ Please tell me which cryptocurrency you want.\n*Example:* /price solana",
                     parse_mode='Markdown')
        return

    crypto_name = command_parts[1].lower()
    bot.send_chat_action(message.chat.id, 'typing')  # Show a "typing..." status

    try:
        # Using the CoinGecko API - it's free and doesn't require an API key for this endpoint.
        api_url = f"https://api.coingecko.com/api/v3/simple/price?ids={crypto_name}&vs_currencies=usd"

        # Make the API request
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)

        data = response.json()

        if crypto_name in data and 'usd' in data[crypto_name]:
            price = data[crypto_name]['usd']
            # Capitalize the first letter for better readability
            formatted_name = crypto_name.capitalize()
            reply_text = f"📈 *{formatted_name} Price:*\n\n`$ {price:,.2f} USD`"
            bot.reply_to(message, reply_text, parse_mode='Markdown')
        else:
            bot.reply_to(message,
                         f"😕 Sorry, I couldn't find the price for '{crypto_name}'.\nPlease check the name and try again. It should be a valid ID like 'bitcoin' or 'solana'.")

    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        bot.reply_to(message, "❌ An error occurred while fetching the price. The API might be down.")
    except Exception as e:
        print(f"An error occurred: {e}")
        bot.reply_to(message, "❌ An unexpected error occurred. Please try again later.")


@bot.message_handler(commands=['image'])
def send_random_image(message):
    """
    Handles the /image command.
    Sends a random high-quality image.
    """
    bot.send_chat_action(message.chat.id, 'upload_photo')  # Show an "uploading photo..." status

    try:
        # Using Picsum Photos for random images. It's simple and requires no API key.
        image_url = "https://picsum.photos/1200/800"

        # We allow redirects and add a timeout
        response = requests.get(image_url, allow_redirects=True, timeout=15)
        response.raise_for_status()

        # The actual image content is in response.content
        image_data = response.content

        bot.send_photo(
            message.chat.id,
            photo=image_data,
            caption="🖼️ Here is your random cool image!",
            reply_to_message_id=message.message_id
        )

    except requests.exceptions.RequestException as e:
        print(f"Error fetching image: {e}")
        bot.reply_to(message, "❌ Sorry, I couldn't fetch an image right now. Please try again later.")


@bot.message_handler(commands=['create'])
def create_ai_image(message):
    """
    Handles the /create command.
    Generates a real AI image based on a user's text prompt.
    """
    prompt = " ".join(message.text.split()[1:])

    if not prompt:
        bot.reply_to(message,
                     "⚠️ Please provide a description for the image you want to create.\n*Example:* /create a happy robot drinking coffee",
                     parse_mode='Markdown')
        return

    # Let the user know we're working on it
    bot.reply_to(message,
                 f"🤖 Roger that! Generating a real AI image of:\n_'{prompt}'_...\n\n(This can take up to 30 seconds)",
                 parse_mode='Markdown')
    bot.send_chat_action(message.chat.id, 'upload_photo')

    try:
        # URL-encode the prompt to ensure spaces and special characters are handled correctly.
        encoded_prompt = quote(prompt)

        # --- Using a real AI image generation service (no key required) ---
        ai_image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

        print(f"Requesting REAL AI image from URL: {ai_image_url}")  # For debugging

        # Add a longer timeout because AI generation can be slow.
        response = requests.get(ai_image_url, timeout=45)
        response.raise_for_status()

        image_data = response.content

        bot.send_photo(
            message.chat.id,
            photo=image_data,
            caption=f"🎨 Here's your AI art for:\n_'{prompt}'_",
            reply_to_message_id=message.message_id,
            parse_mode='Markdown'
        )

    except requests.exceptions.Timeout:
        # This block will run specifically if the request takes too long.
        print("Error: Request timed out.")
        bot.reply_to(message,
                     "⌛️ Sorry, the AI image generator took too long to respond. It might be busy. Please try again in a bit.")

    except requests.exceptions.RequestException as e:
        # This block will catch other network-related errors.
        print(f"Error creating image: {e}")
        bot.reply_to(message,
                     "❌ Sorry, I couldn't create the image. The AI service might be down or there was a network issue.")


@bot.message_handler(func=lambda message: True)
def handle_unknown(message):
    """
    Handles all other messages that are not recognized commands.
    This handler must be the last one to be defined.
    """
    error_text = (
        "😕 Sorry, I don't recognize that command.\n\n"
        "Please use /docs to see the full list of what I can do!"
    )
    bot.reply_to(message, error_text, parse_mode='Markdown')


# --- Bot Polling ---

def main():
    """
    Main function to start the bot's polling loop.
    """
    print("Bot is starting...")
    # The 'none_stop=True' parameter keeps the bot running even if it encounters an error.
    # 'interval=1' sets the polling interval to 1 second.
    bot.infinity_polling(interval=1)
    print("Bot has stopped.")


if __name__ == '__main__':
    main()

