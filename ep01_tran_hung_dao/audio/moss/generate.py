"""Tạo tiếng động bằng MOSS-SoundEffect v2.0 chạy tại máy: python generate.py <thư mục ra> [tên ...]"""
import os,sys,time; os.environ['TORCHDYNAMO_DISABLE']='1'; os.environ.setdefault('HF_HUB_OFFLINE','1'); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'src'))
import torch, numpy as np, soundfile as sf
from moss_soundeffect_v2 import MossSoundEffectPipeline
SOUNDS={
 'war_drums':(10,"Huge ancient Asian war drums beating a slow, heavy battle rhythm outdoors at dawn, deep low booms with long reverberation across a wide river valley, epic cinematic, no music, no voices"),
 'arrow_volley':(8,"A massive volley of hundreds of arrows released from bows, then whooshing overhead through the air and thudding into wooden ship hulls, cinematic battle sound"),
 'ship_hits_stakes':(10,"A huge wooden warship crashes into heavy underwater wooden stakes, deep violent impact, thick timber cracking and splintering, hull groaning, water rushing in"),
 'army_war_cry':(10,"Thousands of male soldiers shouting a fierce war cry together across a river, huge roaring army crowd, distant echo, cinematic battle ambience"),
 'river_night':(12,"Quiet tropical river at night, gentle water lapping against a wooden boat, crickets and frogs in the distance, light breeze through reeds"),
 'campfire':(10,"Close campfire burning at night, warm crackling and popping wood, soft low flame rumble, quiet outdoors"),
 # ---- mo dau: mat chim Lac
 'high_wind':(12,"Soft airy high altitude wind gliding above a sleeping river city at sunset, very gentle, faint distant city hum, peaceful, no birds, no voices"),
 'wing_flaps':(8,"Large majestic bird slowly flapping its wide feathered wings very close to the microphone, soft deep feathery whooshes, calm rhythm"),
 'dive_wind':(8,"Extreme fast dive through the air, rushing wind building up to a roar, steel bridge cables whipping past left and right with swishes, cinematic whoosh"),
 'motorbikes_pass':(10,"Motorbikes and scooters passing by very fast on a wet city road in the evening, doppler swishes, tires on wet asphalt, no horns"),
 'glass_shimmer':(12,"Magical shimmering glass chimes and glittering golden dust particles swirling slowly in the air, ethereal sparkling airy texture, soft warm glow, wonder"),
 'bronze_drum':(10,"Single deep strike on an ancient large bronze drum, rich metallic resonance ringing out for a long time, sacred, in a wide hall"),
 'swirling_leaves':(8,"Dry autumn leaves swirling and skittering along an asphalt street in a gust of wind, close, crisp rustling"),
 'whoosh_up':(8,"Powerful upward whoosh rising into the sky, wind riser growing brighter then dissolving into silence"),
 'orbit_ambience':(12,"Deep space ambience, low warm sub bass drone, slow evolving airy shimmer, vast and calm"),
 # ---- lich su
 'lotus_pond_night':(12,"Quiet night by a lotus pond in an old wooden pavilion, soft crickets, occasional frog, light breeze moving silk curtains, very calm"),
 'banners_flapping':(10,"Dozens of large cloth war banners flapping and snapping in strong wind outdoors, no voices"),
 'sword_draw':(5,"Long steel sword drawn slowly out of its scabbard, bright metallic ring, close, cinematic"),
 'sat_that_chant':(10,"Thousands of soldiers chanting a short two-syllable war cry in unison, repeated three times with pauses, fists hitting chests, huge echo outdoors"),
 'rowing_slow':(12,"Many wooden oars rowing a long wooden boat in steady slow rhythm, oar locks creaking, water strokes and drips, calm river, no voices"),
 'iron_drops_in_water':(5,"Small heavy iron piece dropped into calm river water, single clean plop and splash, ripples, quiet"),
 'ships_at_sea':(12,"Fleet of large old wooden sailing ships at sea, hull timbers creaking slowly, canvas sails flapping, waves washing along the hull, wind"),
 'driving_stakes':(10,"Heavy wooden mallet striking a thick wooden stake into river mud, three slow powerful thuds with pauses, men grunting, night outdoors"),
 'rising_tide':(12,"Tide water rising and flowing gently over a mud flat among wooden stakes, soft trickling and lapping, growing fuller"),
 'river_dawn':(12,"Dawn on a wide tropical river, water birds calling softly in the distance, gentle water, light mist breeze"),
 'rowing_fast':(10,"Rowers paddling small wooden boats very fast, frantic strokes splashing, men breathing hard and shouting, chase on a river"),
 'underwater':(10,"Underwater rumble beneath a big wooden ship passing overhead, muffled low groan, bubbles, dark water pressure"),
 'boarding_battle':(12,"Medieval naval battle aboard wooden ships, swords and spears clashing, men yelling, arrows thudding into wood, chaos, cinematic"),
 'draining_water':(10,"Water draining away quickly from around stranded wooden ships, sucking mud, hull timbers groaning under weight as they tilt"),
 'quiet_aftermath':(12,"Aftermath on a wide river at red dusk, very quiet, slow water lapping against broken wood, distant crows, lonely wind"),
 'ceremonial_drum':(10,"Slow ceremonial temple drum and one bronze bell strike in an old royal courtyard, solemn, long reverb"),
}
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); names=[k for k in (sys.argv[2:] or list(SOUNDS)) if not os.path.exists(f'{out}/{k}.wav')]
    pipe=MossSoundEffectPipeline.from_pretrained("OpenMOSS-Team/MOSS-SoundEffect-v2.0",torch_dtype=torch.bfloat16,device="cuda"); pipe.engine.vram_management_enabled=True
    for k in names:
        seconds,prompt=SOUNDS[k]; t=time.time(); audio=pipe(prompt=prompt,seconds=seconds,num_inference_steps=100,cfg_scale=4.0)[0].float().cpu().numpy().T
        sf.write(f'{out}/{k}.wav',audio/max(1.,abs(audio).max()/.98),48000,subtype='PCM_24'); print(k,seconds,'s,',round(time.time()-t),'s compute',flush=True)
