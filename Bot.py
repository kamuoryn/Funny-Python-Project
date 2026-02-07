import discord
from discord.ext import commands
from PIL import ImageGrab, Image, ImageTk
from winotify import Notification
import io
import os
import random
import webbrowser
import pyttsx3
import subprocess
import ctypes
import datetime
import platform
import asyncio
import tkinter as tk
import pygame
import playsound

current_sound = None   
root = None
PREFIX = "!"
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=PREFIX, intents=intents)

HWND_TOPMOST   = -1
SWP_NOMOVE     = 0x0002
SWP_NOSIZE     = 0x0001
SWP_NOACTIVATE = 0x0010
SWP_SHOWWINDOW = 0x0040

user32 = ctypes.windll.user32

def make_window_topmost(hwnd):
    try:
        user32.SetWindowPos(
            hwnd,
            HWND_TOPMOST,
            0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_SHOWWINDOW
        )
    except:
        pass

@bot.event
async def on_ready():
    global root
    try:
        root = tk.Tk()
        root.withdraw()              # hide dummy root
        root.overrideredirect(True)
        print("Global Tk root initialized successfully")
    except Exception as e:
        print(f"Failed to init global Tk root: {e}")
        root = None
        
@bot.command()
async def showimage(ctx, *, search: str = None):
    if not search:
        await ctx.send("Usage: `!showimage calm.jpg` or `!showimage angry.png`")
        return
    try:
        pictures_folder = os.path.expanduser("~/Pictures")
        if not os.path.isdir(pictures_folder):
            await ctx.send(f"Pictures folder not found.")
            return
        search_term = search.lower().strip()
        found_path = None
        for entry in os.listdir(pictures_folder):
            full_path = os.path.join(pictures_folder, entry)
            if os.path.isfile(full_path) and search_term in entry.lower():
                found_path = full_path
                break
        if not found_path:
            await ctx.send(f"No matching image for '**{search}**'")
            return
        
        def show_overlay():
            import pygame
            import ctypes
            import time
            
            hwnd = None
            try:
                user32 = ctypes.windll.user32
                
                # Minimize all windows using Windows+D shortcut
                shell = ctypes.windll.shell32
                shell.SHGetSetSettings
                
                # Simulate Windows+D (show desktop)
                VK_LWIN = 0x5B
                VK_D = 0x44
                KEYEVENTF_KEYUP = 0x0002
                
                user32.keybd_event(VK_LWIN, 0, 0, 0)
                user32.keybd_event(VK_D, 0, 0, 0)
                time.sleep(0.1)
                user32.keybd_event(VK_D, 0, KEYEVENTF_KEYUP, 0)
                user32.keybd_event(VK_LWIN, 0, KEYEVENTF_KEYUP, 0)
                
                time.sleep(0.3)
                
                # Initialize pygame
                pygame.init()
                
                # Get screen size
                screen_width = user32.GetSystemMetrics(0)
                screen_height = user32.GetSystemMetrics(1)
                
                # Create window
                screen = pygame.display.set_mode((screen_width, screen_height), pygame.NOFRAME | pygame.SHOWN)
                pygame.display.set_caption("Image Overlay")
                
                # Get window handle
                hwnd = pygame.display.get_wm_info()['window']
                
                # Constants
                HWND_TOPMOST = -1
                HWND_NOTOPMOST = -2
                SWP_NOMOVE = 0x0002
                SWP_NOSIZE = 0x0001
                SWP_SHOWWINDOW = 0x0040
                SW_SHOW = 5
                
                # Force window to front
                for _ in range(10):
                    user32.ShowWindow(hwnd, SW_SHOW)
                    user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
                    user32.SetForegroundWindow(hwnd)
                    user32.BringWindowToTop(hwnd)
                    time.sleep(0.05)
                
                # Load and display image
                image = pygame.image.load(found_path)
                
                # Scale image
                img_rect = image.get_rect()
                scale_w = screen_width / img_rect.width
                scale_h = screen_height / img_rect.height
                scale = min(scale_w, scale_h) * 0.9
                
                new_width = int(img_rect.width * scale)
                new_height = int(img_rect.height * scale)
                image = pygame.transform.scale(image, (new_width, new_height))
                img_rect = image.get_rect(center=(screen_width // 2, screen_height // 2))
                
                # Draw everything
                screen.fill((0, 0, 0))
                screen.blit(image, img_rect)
                
                # Text
                font = pygame.font.Font(None, 48)
                text = font.render("Click or press any key to close", True, (255, 255, 255))
                text_rect = text.get_rect(center=(screen_width // 2, screen_height - 80))
                screen.blit(text, text_rect)
                
                pygame.display.flip()
                
                # Force to front again after drawing
                for _ in range(5):
                    user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
                    user32.SetForegroundWindow(hwnd)
                    time.sleep(0.05)
                
                # Event loop with timeout
                running = True
                clock = pygame.time.Clock()
                timeout_seconds = 30
                start_time = time.time()
                frame_count = 0
                close_allowed_time = time.time() + 5  # 5 second delay before closing is allowed
                
                while running:
                    current_time = time.time()
                    
                    # Check timeout
                    if current_time - start_time > timeout_seconds:
                        running = False
                    
                    # Check if close is allowed yet
                    can_close = current_time >= close_allowed_time
                        
                    for event in pygame.event.get():
                        # Only allow closing if 5 seconds have passed
                        if can_close:
                            if event.type == pygame.MOUSEBUTTONDOWN:
                                running = False
                            if event.type == pygame.KEYDOWN:
                                running = False
                        if event.type == pygame.QUIT:
                            running = False
                    
                    # Keep enforcing topmost every 30 frames
                    frame_count += 1
                    if frame_count % 30 == 0:
                        user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
                    
                    clock.tick(60)
                
            except Exception as e:
                print(f"Error in overlay: {e}")
            finally:
                # Remove topmost flag before closing
                if hwnd:
                    try:
                        user32 = ctypes.windll.user32
                        HWND_NOTOPMOST = -2
                        SWP_NOMOVE = 0x0002
                        SWP_NOSIZE = 0x0001
                        user32.SetWindowPos(hwnd, HWND_NOTOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
                    except:
                        pass
                
                # Quit pygame completely
                try:
                    pygame.display.quit()
                    pygame.quit()
                except:
                    pass
        
        # Run in executor
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, show_overlay)
        
        display_name = os.path.basename(found_path)
        await ctx.send(f"Displayed **{display_name}**")
        
    except Exception as e:
        await ctx.send(f"Error: {type(e).__name__}: {str(e)}")

@bot.command()
async def ping(ctx):
    await ctx.send("Pong!")

@bot.command()
async def screenshot(ctx):
    try:
        img = ImageGrab.grab()
        with io.BytesIO() as image_binary:
            img.save(image_binary, 'PNG')
            image_binary.seek(0)
            await ctx.send("Here is your screenshot!", file=discord.File(fp=image_binary, filename='screenshot.png'))
    except Exception as e:
        await ctx.send(f"Error taking screenshot: {e}")

@bot.command()
async def downloadimage(ctx):
    if not ctx.message.attachments:
        await ctx.send("No image attached.")
        return

    attachment = ctx.message.attachments[0]
    filename_lower = attachment.filename.lower()

    if not filename_lower.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp')):
        await ctx.send("Attached file doesn't look like an image.")
        return

    try:
        pictures_folder = os.path.expanduser("~/Pictures")
        os.makedirs(pictures_folder, exist_ok=True)

        # Use original filename, add (1), (2), ... if already exists
        base, ext = os.path.splitext(attachment.filename)
        path = os.path.join(pictures_folder, attachment.filename)
        counter = 1
        while os.path.exists(path):
            path = os.path.join(pictures_folder, f"{base} ({counter}){ext}")
            counter += 1

        await attachment.save(path)
        await ctx.send(f"Downloaded **{attachment.filename}** successfully.")

    except Exception as e:
        await ctx.send(f"Failed to save image: {str(e)}")


@bot.command()
async def downloadsound(ctx):
    if not ctx.message.attachments:
        await ctx.send("No audio file attached.")
        return

    attachment = ctx.message.attachments[0]
    filename_lower = attachment.filename.lower()

    # Common audio extensions
    if not filename_lower.endswith(('.mp3', '.wav', '.ogg', '.flac', '.m4a', '.aac')):
        await ctx.send("Attached file doesn't look like an audio file (mp3/wav/ogg/flac/m4a/aac only).")
        return

    try:
        music_folder = os.path.expanduser("~/Music")
        os.makedirs(music_folder, exist_ok=True)

        base, ext = os.path.splitext(attachment.filename)
        path = os.path.join(music_folder, attachment.filename)
        counter = 1
        while os.path.exists(path):
            path = os.path.join(music_folder, f"{base} ({counter}){ext}")
            counter += 1

        await attachment.save(path)
        await ctx.send(f"Downloaded **{os.path.basename(path)}** to Music folder successfully.")

    except Exception as e:
        await ctx.send(f"Failed to save audio: {str(e)}")


@bot.command()
async def playsound(ctx, *, search: str = None):
    global current_sound

    if not search:
        await ctx.send("Usage: `!playsound name` or `!playsound calm`")
        return

    try:
        music_folder = os.path.expanduser("~/Music")
        if not os.path.isdir(music_folder):
            await ctx.send(f"Music folder not found: {music_folder}")
            return

        search_term = search.lower().strip()
        found_path = None

        for entry in os.listdir(music_folder):
            full_path = os.path.join(music_folder, entry)
            if os.path.isfile(full_path) and search_term in entry.lower():
                if entry.lower().endswith(('.mp3', '.wav', '.ogg', '.flac', '.m4a', '.aac')):
                    found_path = full_path
                    break

        if not found_path:
            await ctx.send(f"No matching audio file found for '**{search}**' in Music folder")
            return

        # Stop any currently playing sound first
        if current_sound:
            current_sound.stop()

        # Initialize mixer if not already (safe to call multiple times)
        pygame.mixer.init()

        # Load and play
        current_sound = pygame.mixer.Sound(found_path)
        current_sound.play()

        display_name = os.path.basename(found_path)
        await ctx.send(f"Playing **{display_name}** in the background")

    except Exception as e:
        await ctx.send(f"Failed to play sound: {str(e)}")


@bot.command()
async def stopsound(ctx):
    global current_sound

    if current_sound:
        current_sound.stop()
        current_sound = None
        await ctx.send("Sound stopped.")
    else:
        await ctx.send("Nothing is playing right now.")
        
@bot.command()
async def randomfile(ctx):
    user_folder = os.path.expanduser("~")
    all_files = []
    for root, dirs, files in os.walk(user_folder):
        for f in files:
            all_files.append(os.path.join(root, f))
    if all_files:
        random_file = random.choice(all_files)
        await ctx.send(f"Random file: {random_file}")
    else:
        await ctx.send("No files found.")

@bot.command()
async def openurl(ctx, url: str):
    try:
        webbrowser.open(url)
        await ctx.send(f"Opened URL: {url}")
    except Exception as e:
        await ctx.send(f"Error opening URL: {e}")

@bot.command()
async def speak(ctx, *, text: str):
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        await ctx.send(f"Spoken: {text}")
    except Exception as e:
        await ctx.send(f"Error with TTS: {e}")

@bot.command()
async def openpic(ctx):
    pictures_folder = os.path.join(os.path.expanduser("~"), "Pictures")
    pics = [f for f in os.listdir(pictures_folder) if os.path.isfile(os.path.join(pictures_folder, f))]
    if pics:
        pic = random.choice(pics)
        path = os.path.join(pictures_folder, pic)
        os.startfile(path)
        await ctx.send(f"Opened picture: {pic}")
    else:
        await ctx.send("No pictures found.")

@bot.command()
async def shutdownpc(ctx):
    try:
        subprocess.run(["shutdown", "/s", "/t", "1"])
        await ctx.send("Shutting down PC...")
    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.command()
async def restartpc(ctx):
    try:
        subprocess.run(["shutdown", "/r", "/t", "1"])
        await ctx.send("Restarting PC...")
    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.command()
async def listcommands(ctx):
    commands_list = [cmd.name for cmd in bot.commands]
    await ctx.send("Available commands:\n" + "\n".join(commands_list))

@bot.command()
async def fun1(ctx):
    await ctx.send("Opening Documents folder...")
    os.startfile(os.path.expanduser("~/Documents"))

@bot.command()
async def fun2(ctx):
    await ctx.send("Playing a beep!")
    ctypes.windll.user32.MessageBeep(0)

@bot.command()
async def fun3(ctx):
    await ctx.send("Opening Notepad...")
    subprocess.Popen(["notepad.exe"])

@bot.command()
async def fun4(ctx):
    await ctx.send("Opening Calculator...")
    subprocess.Popen(["calc.exe"])

@bot.command()
async def fun5(ctx):
    await ctx.send("Changing wallpaper to random color...")
    color = random.randint(0, 0xFFFFFF)
    bmp = os.path.join(os.getenv("TEMP"), "wallpaper.bmp")
    img = ImageGrab.Image.new("RGB", (1920, 1080), (color >> 16 & 255, color >> 8 & 255, color & 255))
    img.save(bmp)
    ctypes.windll.user32.SystemParametersInfoW(20, 0, bmp, 3)

@bot.command()
async def fun6(ctx):
    await ctx.send("Opening Control Panel...")
    subprocess.Popen(["control.exe"])

@bot.command()
async def fun7(ctx):
    await ctx.send("Flashing screen!")
    for _ in range(3):
        ctypes.windll.user32.FlashWindow(ctypes.windll.kernel32.GetConsoleWindow(), True)

@bot.command()
async def fun8(ctx):
    await ctx.send("Opening CMD...")
    subprocess.Popen(["cmd.exe"])

@bot.command()
async def fun9(ctx):
    await ctx.send("Spamming 'Hello!' in chat...")
    await ctx.send("Hello! Hello! Hello!")

@bot.command()
async def fun10(ctx):
    await ctx.send("Opening Downloads folder...")
    os.startfile(os.path.join(os.path.expanduser("~"), "Downloads"))

@bot.command()
async def fun11(ctx):
    await ctx.send("Flipping a coin...")
    await ctx.send("Heads" if random.randint(0,1)==0 else "Tails")

@bot.command()
async def fun12(ctx):
    await ctx.send("Rolling a dice...")
    await ctx.send(str(random.randint(1,6)))

@bot.command()
async def fun13(ctx):
    await ctx.send("Opening Temp folder...")
    os.startfile(os.getenv("TEMP"))

@bot.command()
async def fun14(ctx):
    await ctx.send("Showing local time...")
    await ctx.send(datetime.datetime.now().strftime("%H:%M:%S"))

@bot.command()
async def fun15(ctx):
    await ctx.send("Showing local date...")
    await ctx.send(datetime.datetime.now().strftime("%Y-%m-%d"))

@bot.command()
async def fun16(ctx):
    await ctx.send("Showing PC username...")
    await ctx.send(os.getlogin())

@bot.command()
async def fun17(ctx):
    await ctx.send("Showing PC hostname...")
    await ctx.send(platform.node())

@bot.command()
async def fun18(ctx):
    await ctx.send("Opening Music folder...")
    os.startfile(os.path.join(os.path.expanduser("~"), "Music"))

@bot.command()
async def fun19(ctx):
    await ctx.send("Opening Videos folder...")
    os.startfile(os.path.join(os.path.expanduser("~"), "Videos"))

@bot.command()
async def fun20(ctx):
    await ctx.send("Opening Pictures folder...")
    os.startfile(os.path.join(os.path.expanduser("~"), "Pictures"))

@bot.command()
async def fun21(ctx):
    await ctx.send("Opening Desktop folder...")
    os.startfile(os.path.join(os.path.expanduser("~"), "Desktop"))

@bot.command()
async def fun22(ctx):
    await ctx.send("Playing random beep!")
    ctypes.windll.user32.MessageBeep(random.randint(0,7))

@bot.command()
async def fun23(ctx):
    await ctx.send("Opening Windows Explorer...")
    subprocess.Popen(["explorer.exe"])

@bot.command()
async def fun24(ctx):
    await ctx.send("Telling a joke...")
    await ctx.send("Why did the scarecrow win an award? Because he was outstanding in his field!")

@bot.command()
async def fun25(ctx):
    await ctx.send("Telling a fun fact...")
    await ctx.send("Did you know? Honey never spoils!")

@bot.command()
async def sayhi(ctx):
    await ctx.send(random.choice(["Hi!", "Hello!", "Hey there!", "Yo!"]))

@bot.command()
async def calc(ctx, *, expression):
    try:
        result = eval(expression)
        await ctx.send(f"Result: {result}")
    except Exception as e:
        await ctx.send(f"Invalid expression: {e}")

@bot.command()
async def randomcolor(ctx):
    color = random.randint(0, 0xFFFFFF)
    await ctx.send(f"Random color code: #{color:06X}")

@bot.command()
async def rickroll(ctx):
    webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    await ctx.send("Rickrolled!")

@bot.command()
async def alert(ctx, *, message):
    ctypes.windll.user32.MessageBoxW(0, message, "Alert", 0)

@bot.command()
async def notify(ctx, title, *, message="No message provided"):
    toast = Notification(
        app_id="Discord Bot",
        title=title,
        msg=message,
        duration="short"
    )
    toast.show()

@bot.command()
async def stop(ctx):
    await ctx.send("Bot stopping...")
    await bot.close()

@bot.command()
async def openfolder(ctx, *, folder):
    try:
        os.startfile(folder)
        await ctx.send(f"Opened folder: {folder}")
    except Exception as e:
        await ctx.send(f"Error opening folder: {e}")

@bot.command()
async def playbeep(ctx):
    ctypes.windll.user32.MessageBeep(0)
    await ctx.send("Beep played!")

@bot.command()
async def dice(ctx):
    await ctx.send(str(random.randint(1,6)))

@bot.command()
async def coinflip(ctx):
    await ctx.send("Heads" if random.randint(0,1)==0 else "Tails")

@bot.command()
async def joke(ctx):
    await ctx.send("Why did the computer go to the doctor? Because it caught a virus!")

@bot.command()
async def fact(ctx):
    await ctx.send("Octopuses have three hearts!")

@bot.command()
async def time(ctx):
    await ctx.send(datetime.datetime.now().strftime("%H:%M:%S"))

@bot.command()
async def date(ctx):
    await ctx.send(datetime.datetime.now().strftime("%Y-%m-%d"))

@bot.command()
async def username(ctx):
    await ctx.send(os.getlogin())

@bot.command()
async def hostname(ctx):
    await ctx.send(platform.node())

TOKEN = "Your bot token here"
bot.run(TOKEN)

