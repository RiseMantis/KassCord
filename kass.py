import discord as dc
from dotenv import load_dotenv
from discord.ext import commands
import os
import logging
import io
import numpy as np
from scipy.io import wavfile

load_dotenv()
dc_token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', 
                              encoding='utf-8',
                              mode='w'
                              )

# some audio configs
sec_per_letter = 0.2
sample_rate = 44100

class KassBot(dc.Client):
  async def on_ready(self):
    print(f"Logged on as {self.user}")
  
  async def on_message(self, message):
    if message.author == self.user:
      return
    
    if self.user.mentioned_in(message) and message.reference:
      print("This looks like a job for me")
    

intents = dc.Intents.default()
intents.message_content = True
intents.voice_states = True

kass = commands.Bot(command_prefix='!', intents=intents)

def convert(a):  
  if ord(a.lower()) == 32:
    freq = 0
  else:
    freq = (ord(a.lower()) - 97) * 10 + 220
  
  time_ax = np.linspace(0, sec_per_letter, int(sample_rate * sec_per_letter), False)
  return np.sin(2 * np.pi * freq * time_ax)

def getAudio(text):
  arr = [convert(i) for i in text]
  audio_arr = np.concatenate(arr)
  
  final_audio = (audio_arr * 0.5 * 32767).astype(np.int16)
  byte_io = io.BytesIO()
  wavfile.write(byte_io, sample_rate, final_audio)
  byte_io.seek(0)
  
  return byte_io

@kass.event
async def on_ready():
  print("Jump out of the Show ", kass.user.name)
  
@kass.event
async def on_message(message):
  if message.author == kass.user:
    return
  
  if 'play' in message.content.lower() and '!play' not in message.content.lower():
    print("You like some jazz")
    await message.channel.send(f"{message.author.mention} You Like Jazz?")
  
  if kass.user.mentioned_in(message):
    cleaned_message = message.content.replace(f'<@!{kass.user.id}>', '').replace(f'<@{kass.user.id}>', '').strip()
    target_text = ""
    print(f"cleaned messsage = {cleaned_message}")
    if cleaned_message:
      target_text = cleaned_message
    elif message.reference:
      replied_msg = await message.channel.fetch_message(message.reference.message_id)
      target_text = replied_msg.content
      
    print(f"target text = {target_text}")
    
    if target_text:  
      print("Yessir")
      audio = getAudio(target_text)
      await message.channel.send(
        content=f"Currently Playing: {target_text}",
        file=dc.File(fp=audio, filename=f"{message.author}'s beat.wav")
      )
    else:
      await message.channel.send(f"{message.author.mention} No Message attached. Either write your own messsage or reply to a message")      
  
  await kass.process_commands(message)
  
@kass.command()
async def tune(ctx):
  await ctx.send(f"Tuning to {ctx.author}")

kass.run(dc_token, log_handler=handler, log_level=logging.DEBUG)