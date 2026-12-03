import pygame
pygame.init()
import pymunk
import pymunk.pygame_util
import math
import sys
import random
import os
from variables import *
if debug:
	draw_options = pymunk.pygame_util.DrawOptions(screen)

current_game_state = {
	"player_name": "",
	"position": {"x": 0, "y": 0},
	"mons": [],
	"PC": [],
	"items": {"ball": 100}
}

space = pymunk.Space()
player_body = pymunk.Body(mass=1, moment=float("inf"))
player_body.position = (SCREENWIDTH // 2, SCREENHEIGHT // 2)
player_shape = pymunk.Circle(player_body, radius=30*screenmult)
space.gravity = (0, 0)
player_shape.elasticity, player_shape.friction, player_shape.collision_type = 0.0, 0.7, player_collision
space.add(player_body, player_shape)

clock = pygame.time.Clock()

if debug: # makes sure the player has a mon before starter selection is complete
	current_game_state["mons"].append(mon("Hisuian Zoroark", "Boo", 10, ["Normal", "Ghost"], [0,0,0,0,0], statformula(species["Hisuian Zoroark"].mhp, 10, "HP"), ["Tackle", "Earthquake", "Willow", ""]))
	current_game_state["mons"].append(mon("Chienpao","Wiggles",10,["Ice", "Dark"],[0,0,0,0,0],statformula(species["Chienpao"].mhp, 10, "HP"),["Earthquake", "Uturn", "Swordsdance", ""]))
	current_game_state["mons"].append(mon("Rattata","Squeak",10,["Normal"],[0,0,0,0,0],statformula(species["Rattata"].mhp, 10, "HP"),["Tackle", "Swordsdance", "", ""]))
	current_game_state["mons"].append(mon("Rattata","53",10,["Normal"],[0,0,0,0,0],statformula(species["Rattata"].mhp, 10, "HP"),["Tackle", "Earthquake", "", ""]))
	current_game_state["mons"].append(mon("Rattata","ded",10,["Normal"],[0,0,0,0,0],statformula(species["Rattata"].mhp, 10, "HP"),["Tackle","Uturn", "", ""]))
	current_game_state["mons"].append(mon("Hisuian Zoroark","Other boo",10,["Normal","Ghost"],[0,0,0,0,0], statformula(species["Hisuian Zoroark"].mhp, 10, "HP"), ["Swordsdance","Uturn","Earthquake",""]))

walls = [ # numbers are (starting coord), (ending coord), thickness
	pymunk.Segment(space.static_body, (100, 100), (700, 100), 20 * screenmult)
]

for wall in walls:
	wall.elasticity = 0.0
	wall.friction = 0.5
	wall.collision_type = wall_collision
	space.add(wall)

def on_player_enter_zone(arbiter, space, data):
	player_shape, hit_shape = arbiter.shapes
	zone_object = hit_shape.data
	return True
space.on_collision(player_collision, bush_collision, begin=on_player_enter_zone)

def battle(enemy, type):
	global current_game_state, buttons
	enemyside = []
	playerside = []
	if type == "doubles":
		enemyside.append(enemy[1])
		for i in current_game_state["mons"]:
			if i.chp > 0:
				playerside.append(i)
				break
	enemyside.append(enemy[0])
	for i in current_game_state["mons"]:
		if i.chp > 0:
			if i not in playerside:
				playerside.append(i)
				break
	btnstate = "MAIN"
	monnumber = 0
	usedmoves = [["","", 0, 0]] * len(playerside) # the keyword (switch, use, etc), target (enemy slot 1, enemy slot 2, both, all), move (if use) or mon (if switch), user
	movenumber = 0
	movewait = False
	while True: # determine moves
		screen.blit(battlebackground_image, (0,0))
		if type == "doubles": # adds pokemon to area as needed
			screen.blit(pygame.transform.scale(species[enemyside[0].species].front,(170,170)),(500,50))
			healthbar(200,0,enemyside[0])
			screen.blit(pygame.transform.scale(species[enemyside[1].species].front,(170,170)),(600,100))
			healthbar(200,60,enemyside[1])
			screen.blit(pygame.transform.scale(species[playerside[0].species].front,(225,225)),(260,350))
			screen.blit(pygame.transform.scale(species[playerside[1].species].front,(225,225)),(380,400))
			healthbar(560,540, playerside[0])
			healthbar(560,480, playerside[1])
		else:
			screen.blit(pygame.transform.scale(species[playerside[0].species].front,(225,225)),(300,300))
			healthbar(560,540, playerside[0])
			screen.blit(pygame.transform.scale(species[enemyside[0].species].front,(170,170)),(550,50))
			healthbar(200,0,enemyside[0])
		if btnstate not in ["BAG", "MONS"]:
			screen.blit(battleui_image,(0,0))
		if movenumber == 0:
			if monnumber < len(playerside):
				match btnstate:
					case "MAIN":
						#trect = pygame.Rect(10,10,180,350)
						#tsurface = bigfont.render(f"What will {playerside[monnumber].name} do?", True, (0,0,0), None)
						#screen.blit(tsurface,trect)
						for b in ["battle_attack","battle_bag","battle_mons","battle_run"]:
							buttons[b].draw(screen)
						for event in pygame.event.get():
							if event.type == pygame.MOUSEBUTTONDOWN:
								if event.button == 1:
									if buttons["battle_attack"].is_clicked(event.pos):
										btnstate = "ATTACK"
									elif buttons["battle_bag"].is_clicked(event.pos):
										btnstate = "BAG"
										scrollamount = 0
									elif buttons["battle_mons"].is_clicked(event.pos):
										btnstate = "MONS"
									elif buttons["battle_run"].is_clicked(event.pos): # will make it more difficult to run from more difficult opponents later
										return "OVERWORLD"
					case "BAG":
						itembtns = []
						for event in pygame.event.get():
							if event.type == pygame.MOUSEWHEEL:
								scrollamount += event.y
								if scrollamount < 0:
									scrollamount = 0
								if scrollamount > 20 + 50 * len(current_game_state["items"]):
									scrollamount = 20 + 50 * len(current_game_state["items"])
						for item in current_game_state["items"]:
							itembtns.append(btn(20,20 + 50 * current_game_state["items"].index(item) + scrollamount, 160, 30, f"{item}: {current_game_state["items"][item]}"))
						btnstate = "MAIN"#currently to stop it from breaking
					case "ATTACK":
						move = ""
						abtns = [
							btn(20, 10, 180, 120, playerside[monnumber].moves[0]),
							btn(20, 140, 180, 120, playerside[monnumber].moves[1]),
							btn(20, 270, 180, 120, playerside[monnumber].moves[2]),
							btn(20, 400, 180, 120, playerside[monnumber].moves[3]),
							btn(20, 540, 180, 60, "exit")
						]
						for b in abtns:
							b.draw(screen)
						for event in pygame.event.get():
							if event.type == pygame.MOUSEBUTTONDOWN:
								if event.button == 1:
									if abtns[0].is_clicked(event.pos):
										if playerside[monnumber].moves[0] != "":
											move = playerside[monnumber].moves[0]
									if abtns[1].is_clicked(event.pos):
										if playerside[monnumber].moves[1] != "":
											move = playerside[monnumber].moves[1]
									if abtns[2].is_clicked(event.pos):
										if playerside[monnumber].moves[2] != "":
											move = playerside[monnumber].moves[2]
									if abtns[3].is_clicked(event.pos):
										if playerside[monnumber].moves[3] != "":
											move = playerside[monnumber].moves[3]
									if abtns[4].is_clicked(event.pos):
										btnstate = "MAIN"
						if move != "":
							if moves[move].targeting == "all":
								usedmoves[monnumber] = ["use","all",move,playerside[monnumber]]
								monnumber += 1
								btnstate = "MAIN"
							elif moves[move].targeting == "both":
								usedmoves[monnumber] = ["use","both",move,playerside[monnumber]]
								monnumber += 1
								btnstate = "MAIN"
							elif moves[move].targeting == "self":
								usedmoves[monnumber] = ["use","self",move,playerside[monnumber]]
								monnumber += 1
								btnstate = "MAIN"
							elif type == "doubles":
								btnstate = "TARGET"
							else:
								usedmoves[monnumber] = ["use","both",move,playerside[monnumber]]
								monnumber += 1
								btnstate = "MAIN"
					case "TARGET":
						tarbtns = [
							btn(20,200,85,60,"enemy 1"),
							btn(115,200,85,60,"enemy 2"),
							btn(60,270,100,60, "ally"),
							btn(20,350,180,60,"back")
						]
						trect = pygame.Rect(10,10,180,180)
						tsurface = bigfont.render("Which mon is being targeted?", True, (0,0,0))
						screen.blit(tsurface,trect)
						for b in tarbtns:
							b.draw(screen)
						for event in pygame.event.get():
							if event.type == pygame.MOUSEBUTTONDOWN:
								if event.button == 1:
									if tarbtns[3].is_clicked(event.pos):
										btnstate = "ATTACK"
									if tarbtns[0].is_clicked(event.pos):
										usedmoves[monnumber] = ["use","enemy 1",move,playerside[monnumber]]
									if tarbtns[1].is_clicked(event.pos):
										usedmoves[monnumber] = ["use","enemy 2",move,playerside[monnumber]]
									if tarbtns[2].is_clicked(event.pos):
										usedmoves[monnumber] = ["use","ally",move,playerside[monnumber]]
						if usedmoves[monnumber] != ["", "", 0, 0]:
							monnumber += 1
							btnstate = "MAIN"
					case "MONS":
						monbtns = []
						for i in range(len(current_game_state["mons"])):
							if current_game_state["mons"][i] in playerside:
								monbtns.append(btn(40 + 385 * (i % 2), 40 + 183 * ((i // 2) % 3), 335, 133, current_game_state["mons"][i].name + "," + current_game_state["mons"][i].species, (0,141,191)))
							elif current_game_state["mons"][i].chp <= 0:
								monbtns.append(btn(40 + 385 * (i % 2), 40 + 183 * ((i // 2) % 3), 335, 133, current_game_state["mons"][i].name + "," + current_game_state["mons"][i].species, (255,0,0)))
							else:
								monbtns.append(btn(40 + 385 * (i % 2), 40 + 183 * ((i // 2) % 3), 335, 133, current_game_state["mons"][i].name + "," + current_game_state["mons"][i].species))
						for i in range(6 - len(monbtns)):
							monbtns.append(btn(40 + 385 * (i % 2), 40 + 183 * (((i + len(monbtns) + 1) // 2) % 3),335,133,""))
						monbtns.append(btn(350,570,100,30,"back",(0,0,255)))
						screen.blit(monbackground_image, (0,0))
						for b in monbtns:
							b.draw(screen)
						for event in pygame.event.get():
							if event.type == pygame.MOUSEBUTTONDOWN: # the keyword (switch, use, etc), target (enemy slot 1, enemy slot 2, both, all), move (if use) or mon (if switch), user
								if event.button == 1:
									if monbtns[0].is_clicked(event.pos) and len(current_game_state["mons"]) > 0:
										if monbtns[0] not in playerside and current_game_state["mons"][0].chp > 0:
											usedmoves[monnumber] = ["switch", "self", current_game_state["mons"][0], playerside[monnumber]]
											monnumber += 1
									elif monbtns[1].is_clicked(event.pos) and len(current_game_state["mons"]) > 1:
										if monbtns[1] not in playerside and current_game_state["mons"][1].chp > 0:
											usedmoves[monnumber] = ["switch", "self", current_game_state["mons"][1], playerside[monnumber]]
											monnumber += 1
									elif monbtns[2].is_clicked(event.pos) and len(current_game_state["mons"]) > 2:
										if monbtns[2] not in playerside and current_game_state["mons"][2].chp > 0:
											usedmoves[monnumber] = ["switch", "self", current_game_state["mons"][2], playerside[monnumber]]
											monnumber += 1
									elif monbtns[3].is_clicked(event.pos) and len(current_game_state["mons"]) > 3:
										if monbtns[3] not in playerside and current_game_state["mons"][3].chp > 0:
											usedmoves[monnumber] = ["switch", "self", current_game_state["mons"][3], playerside[monnumber]]
											monnumber += 1
									elif monbtns[4].is_clicked(event.pos) and len(current_game_state["mons"]) > 4:
										if monbtns[4] not in playerside and current_game_state["mons"][4].chp > 0:
											usedmoves[monnumber] = ["switch", "self", current_game_state["mons"][4], playerside[monnumber]]
											monnumber += 1
									elif monbtns[5].is_clicked(event.pos) and len(current_game_state["mons"]) > 5:
										if monbtns[5] not in playerside and current_game_state["mons"][5].chp > 0:
											usedmoves[monnumber] = ["switch", "self", current_game_state["mons"][5], playerside[monnumber]]
											monnumber += 1
									elif monbtns[6].is_clicked(event.pos):
										btnstate = "MAIN"
			else:
				ecount = 0
				enemymoves = [["","",-1,0]] * len(enemyside) # the keyword (switch, use, etc), target (enemy slot 1, enemy slot 2, both, all), move (if use) or mon (if switch), user
				for e in enemyside:
					m = random.choice(e.moves)
					if type == "doubles" and moves[m].targeting == "one":
						if random.randint(1,2) == 1:
							t = "enemy 1"
						else:
							t = "enemy 2"
					else:
						if moves[m].targeting != "one":
							t = moves[m].targeting
						else:
							t = "both"
					enemymoves[ecount] = ["use",t,m,e]
					ecount += 1
				# will code actual enemy AI later
				movelist = []
				print(usedmoves)
				for m in enemymoves + usedmoves:
					print(m)
					if len(movelist) == 0:
						movelist.append(m)
					elif len(movelist) < len(enemymoves + usedmoves):
						if m[0] == "switch":
							movelist.insert(0,m)
						for i in range(len(movelist)):
							if moves[m[2]].priority > moves[movelist[i][2]].priority:
								movelist.insert(i,m)
								break
							elif moves[m[2]].priority == moves[movelist[i][2]].priority:
								if species[m[3].species].Speed > species[movelist[i][3].species].Speed:
									movelist.insert(i,m)
									break
								elif species[m[3].species].Speed == species[movelist[i][3].species].Speed:
									if random.randint(1,2) == 1:
										movelist.insert(i,m)
									else:
										movelist.insert(i + 1,m)
									break
							else:
								if species[m[3].species].Speed < species[movelist[i][3].species].Speed:
									if i == len(movelist) - 1:
										movelist.append(m)
					else:
						break
				movenumber = 1
		else:
			mv = movelist[movenumber - 1]
			if not movewait:
				if mv[0] != "switch":
					if moves[mv[2]].accuracy == "--":
						miss = False
					else:
						miss = moves[mv[2]].accuracy < (random.random() * 100)
				if mv[3].condition == "Paralize":
					if random.random() < 0.25:
						miss = True
						missreason = "Paralize"
				elif mv[3].condition in ["Sleep 0", "Sleep 1", "Sleep 2"]:
					miss = True
					missreason = "Sleep"
				elif mv[3].condition == "Sleep 3":
					mv[3].condition = None
				playside = mv in usedmoves
				match mv[0]:
					case "switch":
						if playside:
							if len([x for x in current_game_state["mons"] if x.chp > 0 and x not in playerside]) > 0:
								movewait = True
						else:
							enemyside[enemyside.index(mv[3])] == random.choice([x for x in enemy if x not in enemyside])
					case "use":
						print(f"{mv[2]} used")
						match moves[mv[2]].category:
							case "Physical" | "Special":
								if not miss:
									print(f"{mv[2]} hit")
									match mv[1]:
										case "both":
											if playside:
												for m in enemyside:
													m.chp -= damagecalc(mv[2],mv[3],m,len(enemyside))
											else:
												for m in playerside:
													m.chp -= damagecalc(mv[2],mv[3],m,len(enemyside))
										case "all":
											all = enemyside + playerside
											all.pop(all.index(m[3]))
											for m in all:
												m.chp -= damagecalc(mv[2],mv[3],m,len(enemyside))
												print(f"{m.name} hit by earthquake")
										case "ally":
											a = playerside
											a.pop(a.index(m[3]))
											for m in a:
												m.chp -= damagecalc(mv[2],mv[3],m,len(a))
										case "enemy 1":
											if playside:
												enemyside[0].chp -= damagecalc(mv[2],mv[3],enemyside[0],1)
											else:
												playerside[0].chp -= damagecalc(mv[2],mv[3],playerside[0],1)
										case "enemy 2":
											if playside:
												enemyside[1].chp -= damagecalc(mv[2],mv[3],enemyside[1],1)
											else:
												playerside[1].chp -= damagecalc(mv[2],mv[3],playerside[1],1)
								movenumber += 1
							case "Status":
								if not miss:
									print("status not done")
								movenumber += 1
							case "PhysSwitch":
								if not miss:
									match mv[1]:
										case "both":
											if playside:
												for m in enemyside:
													m.chp -= damagecalc(m[2][0],m[3],m,len(enemyside))
											else:
												for m in playerside:
													m.chp -= damagecalc(m[2][0],m[3],m,len(playerside))
										case "all":
											all = enemyside + playerside
											all.pop(all.index(m[3]))
											for m in all:
												m.chp -= damagecalc(mv[2][0],mv[3],m,len(enemyside))
										case "ally":
											a = playerside
											a.pop(a.index(m[3]))
											for m in a:
												m.chp -= damagecalc(mv[2][0],mv[3],m,len(a))
										case "enemy 1":
											enemyside[0].chp -= damagecalc(mv[2],mv[3],enemyside[0],1)
										case "enemy 2":
											enemyside[1].chp -= damagecalc(mv[2],mv[3],enemyside[1],1)
									if playside:
										if len([x for x in current_game_state["mons"] if x.chp > 0 and x not in playerside]) > 0:
											movewait = True
									elif len([x for x in enemy if x.chp > 0 and x not in enemyside]) > 0:
										enemyside[enemyside.index(mv[3])] == random.choice([x for x in enemy if x.chp > 0 and x not in enemyside])
						if not miss and moves[mv[2]].effects != None and not movewait:
							for fx in moves[mv[2]].effects:
								if isinstance(fx, str):
									f = fx[0]
								else:
									f = fx
								match f:
									case "Burn":
										match mv[1]:
											case "self":
												if mv[3].condition == None and "Fire" not in mon.type:
													mv[3].condition = "Burn"
											case "enemy 1":
												if enemyside[0].condition == None and "Fire" not in mon.type:
													enemyside[0].condition = "Burn"
											case "enemy 2":
												if enemyside[1].condition == None and "Fire" not in mon.type:
													enemyside[1].condition = "Burn"
											case "both":
												for e in enemyside:
													if e.condition == None and "Fire" not in mon.type:
														e.condition = "Burn"
											case "all":
												for a in enemyside + playerside:
													if a != mv[3]:
														if a.condition == "None" and "Fire" not in mon.type:
															a.condition = "Burn"
											case "ally":
												a = playerside
												a.pop(a.index(mv[3]))
												for mon in a:
													if mon.condition == None and "Fire" not in mon.type:
														mon.condition = "Burn"
									case "Attack" | "Defense" | "SpA" | "SpD" | "Speed": # will add accuracy and evasion later
										stat = ["Attack", "Defense", "SpA", "SpD", "Speed"].index(fx[1])
										match mv[1]:
											case "self":
												mv[3].stat_mods[stat] += fx[1]
												if mv[3].stat_mods[stat] > 6:
													mv[3].stat_mods[stat] = 6
												elif mv[3].stat_mods[stat] < -6:
													mv[3].stat_mods[stat] = -6
											case "enemy 1" | "enemy 2":
												target = ["enemy 1", "enemy 2"].index(mv[1])
												enemyside[target].stat_mods[stat] += fx[1]
												if enemyside[target].stat_mods[stat] >= 6:
													enemyside[target].stat_mods[stat] = 6
												elif enemyside[target].stat_mods[stat] <= -6:
													enemyside[target].stat_mods[stat] = -6
											case "both":
												for m in enemyside:
													m.stat_mods[stat] += fx[1]
													if m.stat_mods[stat] >= 6:
														m.stat_mods[stat] = 6
													elif m.stat_mods[stat] <= -6:
														m.stat_mods[stat] = -6
									case "MyAttack" | "MyDefense" | "MySpA" | "MySpD" | "MySpeed": # will add accuracy and evasion later
										stat = ["Attack", "Defense", "SpA", "SpD", "Speed"].index(fx[1])
										mv[3].stat_mods[stat] += fx[1]
										if mv[3].stat_mods[stat] > 6:
											mv[3].stat_mods[stat] = 6
										elif mv[3].stat_mods[stat] < -6:
											mv[3].stat_mods[stat] = -6
									case "Confusion":
										match mv[1]:
											case "self":
												if "Confusion" not in mv[3].volatiles:
													if random.random() * 100 < fx[1]:
														mv[3].volatiles.append("Confusion")
											case "both":
												for e in enemyside:
													if "Confusion" not in e.volatiles:
														if random.random() * 100 < fx[1]:
															e.volatiles.append("Confusion")
											case "enemy 1" | "enemy 2":
												e = ["enemy 1", "enemy 2"].index(mv[1])
												if "Confusion" not in enemyside[e].volatiles:
													if random.random() * 100 < fx[1]:
														enemyside[e].volatiles.append("Confusion")
											case "all":
												all = enemyside + playerside
												all.pop(mv[3])
												for a in all:
													if "Confusion" not in a.volatiles:
														if random.random() * 100 < fx[1]:
															a.volatiles.append("Confusion")
									case "Recoil": # currently based on percent damage done, will do based on MHP later
										match mv[2]:
											case "Dmg":
												match mv[1]:
													case "self":
														mv[3].chp -= fx[1] * damagecalc(mv[2],mv[3],mv[3],1)
													case "enemy 1" | "enemy 2":
														mv[3].chp -= fx[1] * damagecalc(mv[2],mv[3],enemyside[["enemy 1", "enemy 2"].index(mv[1])],1)
													case "both":
														for e in enemyside:
															mv[3].chp -= fx[1] * damagecalc(mv[2],mv[3],e,len(enemyside))
													case "all":
														for a in [x for x in enemyside + playerside if x != mv[3]]:
															mv[3].chp -= fx[1] * damagecalc(mv[2],mv[3],a,len([x for x in enemyside + playerside if x != mv[3]]))
											case "MHP":
												mv[3].chp -= statformula(species[mv[3].species].mhp,mv[3].level, "HP") * 0.5
									case "Paralize":
										match mv[1]:
											case "self":
												if mv[3].condition == None and "Electric" not in mon.type:
													mv[3].condition = "Paralize"
											case "enemy 1":
												if enemyside[0].condition == None and "Electric" not in mon.type:
													enemyside[0].condition = "Paralize"
											case "enemy 2":
												if enemyside[1].condition == None and "Electric" not in mon.type:
													enemyside[1].condition = "Paralize"
											case "both":
												for e in enemyside:
													if e.condition == None and "Electric" not in mon.type:
														e.condition = "Paralize"
											case "all":
												for a in enemyside + playerside:
													if a != mv[3]:
														if a.condition == "None" and "Electric" not in mon.type:
															a.condition = "Paralize"
											case "ally":
												a = playerside
												a.pop(a.index(mv[3]))
												for mon in a:
													if mon.condition == None and "Electric" not in mon.type:
														mon.condition = "Paralize"
				if movenumber == len(movelist):
					for m in movelist:
						if m[0] != "switch":
							match m[3].condition:
								case "Burn":
									m[3].chp -= statformula(m[3].chp, m[3].level, "HP") / 8
									print(f"{m[3].name} was damaged by burn")
								case "Paralize":
									if random.random() * 100 < 50:
										mv[3].condition = None
						for v in m[3].volatiles:
							match v:
								case "Confusion":
									if random.random() * 100 < 50 and mv[0] != "switch":
										v.volatiles.pop("Confusion")
					for m in playerside:
						if m.chp <= 0:
							if len([x for x in current_game_state["mons"] if x.chp > 0 and x not in playerside]) > 0:
								movewait = True
							else:
								playerside.pop(playerside.index(m))
					for m in enemyside:
						if m.chp <= 0:
							if len([x for x in enemy if x.chp > 0 and x not in enemyside]) > 0:
								enemyside[enemyside.index[m]] == random.choice([x for x in enemy if x.chp > 0 and x not in enemyside])
							else:
								enemyside.pop(enemyside.index(m))
							# will add enemy AI later
			else: # this is if used switching move
				monbtns = []
				for i in range(len(current_game_state["mons"])):
					if current_game_state["mons"][i] in playerside:
						monbtns.append(btn(40 + 385 * (i % 2), 40 + 183 * (((i + 1) // 2) % 3), 335, 133, current_game_state["mons"][i].name + "," + current_game_state["mons"][i].species, (0,141,191)))
					elif current_game_state["mons"][i].chp <= 0:
						monbtns.append(btn(40 + 385 * (i % 2), 40 + 183 * (((i + 1) // 2) % 3), 335, 133, current_game_state["mons"][i].name + "," + current_game_state["mons"][i].species, (255,0,0)))
					else:
						monbtns.append(btn(40 + 385 * (i % 2), 40 + 183 * (((i + 1) // 2) % 3), 335, 133, current_game_state["mons"][i].name + "," + current_game_state["mons"][i].species))
				for i in range(6 - len(monbtns)):
					monbtns.append(btn(40 + 385 * (i % 2), 40 + 183 * (((i + len(monbtns) + 1) // 2) % 3),335,133,""))
				monbtns.append(btn(350,600,100,30,"back",(0,0,255)))
				screen.blit(monbackground_image, (0,0))
				for b in monbtns:
					b.draw(screen)
				for event in pygame.event.get():
					if event.type == pygame.MOUSEBUTTONDOWN:
						if event.button == 1:
							if monbtns[0].is_clicked(event.pos) and len(current_game_state["mons"]) > 0:
								if monbtns[0] not in playerside and current_game_state["mons"][0].chp > 0:
									playerside[monnumber] = current_game_state["mons"][0]
									movewait = False
									movenumber += 1
							elif monbtns[1].is_clicked(event.pos) and len(current_game_state["mons"]) > 1:
								if monbtns[1] not in playerside and current_game_state["mons"][1].chp > 0:
									playerside[monnumber] = current_game_state["mons"][1]
									movewait = False
									movenumber += 1
							elif monbtns[2].is_clicked(event.pos) and len(current_game_state["mons"]) > 2:
								if monbtns[2] not in playerside and current_game_state["mons"][2].chp > 0:
									playerside[monnumber] = current_game_state["mons"][2]
									movewait = False
									movenumber += 1
							elif monbtns[3].is_clicked(event.pos) and len(current_game_state["mons"]) > 3:
								if monbtns[3] not in playerside and current_game_state["mons"][3].chp > 0:
									playerside[monnumber] = current_game_state["mons"][3]
									movewait = False
									movenumber += 1
							elif monbtns[4].is_clicked(event.pos) and len(current_game_state["mons"]) > 4:
								if monbtns[4] not in playerside and current_game_state["mons"][4].chp > 0:
									playerside[monnumber] = current_game_state["mons"][4]
									movewait = False
									movenumber += 1
							elif monbtns[5].is_clicked(event.pos) and len(current_game_state["mons"]) > 5:
								if monbtns[5] not in playerside and current_game_state["mons"][5].chp > 0:
									playerside[monnumber] = current_game_state["mons"][5]
									movewait = False
									movenumber += 1
			if movenumber > len(movelist) and not movewait:
				fin = False
				if len(enemyside) > 0:
					for mon in enemyside:
						if mon.chp > 0:
							fin = True
							break
				if fin == False:
					return "OVERWORLD"
				fin = False
				for mon in playerside:
					if mon.chp > 0:
						fin = True
						break
				if fin == False:
					return "OVERWORLD"
				movenumber = 0
				monnumber = 0
		pygame.display.flip()
		clock.tick(60)

def main():
	global state, current_game_state
	running = True
	encounter = []
	safe = safenumber()
	while running:
		screen.blit(background_image, (0,0))
		keys = pygame.key.get_pressed()
		events = pygame.event.get()
		for event in events: # single time things
			if event.type == pygame.QUIT:
				running = False
		if state == "OVERWORLD":
			player_screen_x, player_screen_y = SCREENWIDTH // 2, SCREENHEIGHT // 2
			player_rect = player_image.get_rect(center=(player_screen_x, player_screen_y))
			keys = pygame.key.get_pressed()
			if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
				playerspeed = 250 * screenmult
			else:
				playerspeed = 150 * screenmult
			vx, vy = 0, 0
			if (keys[pygame.K_LEFT] != keys[pygame.K_RIGHT]) and (keys[pygame.K_UP] != keys[pygame.K_DOWN]):
				playerspeed /= math.sqrt(2)
			if keys[pygame.K_LEFT]:
				vx += -playerspeed
			if keys[pygame.K_RIGHT]:
				vx += playerspeed
			if keys[pygame.K_UP]:
				vy += -playerspeed
			if keys[pygame.K_DOWN]:
				vy += playerspeed
			player_body.velocity = (vx, vy)
			distance_moved = player_body.velocity.length
			camera_x, camera_y = (SCREENWIDTH // 2) - player_body.position.x, (SCREENHEIGHT // 2) - player_body.position.y
			collision_rects = []
			for bush in bushzones:
				bush_rect = pygame.Rect(bush.x + camera_x, bush.y + camera_y, bush.width, bush.height)
				collision_rects.append(bush_rect)
				screen.blit(bush_image, bush_rect)
			hit_index = player_rect.collidelist(collision_rects)
			if hit_index != -1 and distance_moved > 0:
				safe -= distance_moved
				if safe <= 0:
					current_bush = bushzones[hit_index]
					version = "singles"
					if random.random() < 0.750 and len(current_game_state["mons"]) > 1: # These movesets have not been defined
						enemy = random.choice(spawnzones[current_bush.pool][0])
						l = random.randint(spawnzones[current_bush.pool][1], spawnzones[current_bush.pool][2])
						encounter.append(mon(enemy, enemy, l, species[enemy].type, [0,0,0,0,0], statformula(species[enemy].mhp, l, "HP"), ["Tackle"])) # will add movesets later
						version = "doubles"
					enemy = random.choice(spawnzones[current_bush.pool][0])
					l = random.randint(spawnzones[current_bush.pool][1], spawnzones[current_bush.pool][2])
					encounter.append(mon(enemy, enemy, l, species[enemy].type, [0,0,0,0,0], statformula(species[enemy].mhp, l, "HP"), ["Tackle"])) # will add movesets later
					state = "BATTLE"
					safe = safenumber()
			space.step(1 / FPS)
			screen.blit(player_image, player_rect)
			if debug: # shows debug stuff
				for w in walls: # shows wall hitboxes
					p1 = w.a
					p2 = w.b
					screen_p1 = (p1.x + camera_x, p1.y + camera_y)
					screen_p2 = (p2.x + camera_x, p2.y + camera_y)
					pygame.draw.line(screen, (200, 0, 0), screen_p1, screen_p2, int(wall.radius * 2))
				draw_options.transform = pymunk.Transform.translation(camera_x, camera_y)
				space.debug_draw(draw_options) # shows player hitbox
		if state == "BATTLE":
			state = battle(encounter, version)
			encounter = []
		if state == "START":
			screen.blit(start_screen, (0,0))
		pygame.display.flip()
		clock.tick(60)
	return
main()
pygame.quit()
sys.exit()
