Scriptname TM_Sort extends Quest
{The basket by the door, and the chests that ask before they open. What goes in is what comes out, to the last arrow.}

TM_Home Property H Auto
TM_Main Property Main Auto
Actor Property PlayerRef Auto
ObjectReference Property Basket Auto
ObjectReference[] Property Chests Auto
{0 weapons and arrows, 1 armour, 2 clothes and jewellery, 3 food and drink, 4 potions, 5 ingredients, 6 soul gems and scrolls,
7 books, 8 ore and ingots and hides, 9 everything else, 10 bedside, 11 bottles, 12 larder}
int[] Property ChestRoom Auto
{Which room each stands in. -1 the hall.}
FormList Property Ours Auto
{Anything of this house's own goes straight back to him.}
Ingredient[] Property Pantry Auto
{What a cook wants, though the game calls it something for the stillroom.}
Keyword Property KwFood Auto
Keyword Property KwJewel Auto
Keyword Property KwClothes Auto
Keyword Property KwClothesToo Auto
Keyword[] Property KwOre Auto
Message[] Property BenchMenu Auto
{One for each chest that stands by a bench: 0 open it, 1 hand me everything for this, 2 put the rest back, 3 leave it}
int[] Property BenchChest Auto
Sound Property SndLid Auto

bool Property Busy = False Auto Hidden
{Things are on their way from one box to another just now.}
int Again_ = -1
int Moved = 0
int Odd = 0
string Property Last Auto Hidden

Function Wake()
	Busy = False
	Again_ = -1
	If Basket.GetNumItems() > 0
		Busy = True
		RegisterForSingleUpdate(2.0)
	EndIf
EndFunction

; He has opened the basket. The clock stops while it is open, so this comes round when he has closed it.
Function Watch()
	If !Busy
		Busy = True
		Moved = 0
		Odd = 0
		RegisterForSingleUpdate(0.3)
	EndIf
EndFunction

; A room has just been lit: what was waiting for its chests goes down to them.
Function Again(int aiRoom)
	Again_ = aiRoom
	If !Busy
		Busy = True
		Moved = 0
		Odd = 0
		RegisterForSingleUpdate(0.5)
	EndIf
EndFunction

Event OnUpdate()
	If !Busy
		Return
	EndIf
	If !Main.InBarrow()
		Busy = False
		Return
	EndIf
	If Empty(Basket, 20, False)
		RegisterForSingleUpdate(0.25)
		Return
	EndIf
	If Again_ >= 0
		If Empty(Chests[9], 20, True)
			RegisterForSingleUpdate(0.25)
			Return
		EndIf
		Again_ = -1
	EndIf
	Busy = False
	If Moved > 0
		SndLid.Play(Basket)
		If Odd > 0
			Debug.Notification("Put away. " + Odd + " of it went under Everything Else, for want of a better word.")
		Else
			Debug.Notification("Put away, every piece of it, where it goes.")
		EndIf
		Moved = 0
		Odd = 0
	EndIf
EndEvent

; Up to so many things out of one box and into the right ones. True if there may be more to do.
bool Function Empty(ObjectReference akFrom, int aiMany, bool abOnlyOthers)
	int i = akFrom.GetNumItems()
	int did = 0
	int seen = 0
	While i > 0 && did < aiMany && seen < 400
		i -= 1
		seen += 1
		Form f = akFrom.GetNthForm(i)
		If f
			int to = Goes(f)
			int n = akFrom.GetItemCount(f)
			If n > 0
				If to < 0 || !Chests[to]
					akFrom.RemoveItem(f, n, True, PlayerRef)
					did += 1
				ElseIf !abOnlyOthers || Chests[to] != akFrom
					akFrom.RemoveItem(f, n, True, Chests[to])
					did += 1
					Moved += n
					If to == 9
						Odd += n
					EndIf
				EndIf
			EndIf
		EndIf
	EndWhile
	Return did > 0 && akFrom.GetNumItems() > 0 && (!abOnlyOthers || did >= aiMany)
EndFunction

; -1 his own pocket. First match wins.
int Function Goes(Form akWhat)
	int k = Kind(akWhat)
	If k < 0
		Return -1
	EndIf
	If ChestRoom[k] >= 0 && H.Room[ChestRoom[k]] != 2
		; that room is still bricked up. The hall minds it until then.
		Return 9
	EndIf
	Return k
EndFunction

int Function Kind(Form akWhat)
	If akWhat as Key || Ours.HasForm(akWhat)
		Return -1
	ElseIf akWhat as Weapon || akWhat as Ammo
		Return 0
	ElseIf akWhat as Armor
		If akWhat.HasKeyword(KwJewel) || akWhat.HasKeyword(KwClothes) || akWhat.HasKeyword(KwClothesToo)
			Return 2
		EndIf
		Return 1
	ElseIf akWhat as Potion
		If (akWhat as Potion).IsFood() || akWhat.HasKeyword(KwFood)
			Return 3
		EndIf
		Return 4
	ElseIf akWhat as Ingredient
		If Pantry.Find(akWhat as Ingredient) >= 0
			; salt, flour and eggs are wanted at the oven, not in the stillroom
			Return 3
		EndIf
		Return 5
	ElseIf akWhat as SoulGem || akWhat as Scroll
		Return 6
	ElseIf akWhat as Book
		Return 7
	EndIf
	int i = 0
	While i < KwOre.Length
		If akWhat.HasKeyword(KwOre[i])
			Return 8
		EndIf
		i += 1
	EndWhile
	Return 9
EndFunction

; ---------------------------------------------------------------- a chest beside a bench

Function Bench(int aiWhich, ObjectReference akChest)
	int m = BenchChest.Find(aiWhich)
	If m < 0
		akChest.Activate(PlayerRef, True)
		Return
	EndIf
	int b = BenchMenu[m].Show()
	If b == 0
		akChest.Activate(PlayerRef, True)
	ElseIf b == 1
		HandOver(akChest)
	ElseIf b == 2
		PutBack(aiWhich, akChest)
	EndIf
EndFunction

Function HandOver(ObjectReference akChest)
	If akChest.GetNumItems() == 0
		Debug.Notification("There is nothing in it to hand over.")
	Else
		SndLid.Play(akChest)
		akChest.RemoveAllItems(PlayerRef, True, True)
		Debug.Notification("All of it, in your arms.")
	EndIf
EndFunction

; Everything of this chest's kind, and nothing he is wearing or has marked as a favourite.
Function PutBack(int aiWhich, ObjectReference akChest)
	int i = PlayerRef.GetNumItems()
	int n = 0
	While i > 0
		i -= 1
		Form f = PlayerRef.GetNthForm(i)
		If f && Kind(f) == aiWhich && !PlayerRef.IsEquipped(f) && !Game.IsObjectFavorited(f)
			int c = PlayerRef.GetItemCount(f)
			PlayerRef.RemoveItem(f, c, True, akChest)
			n += c
		EndIf
	EndWhile
	If n > 0
		SndLid.Play(akChest)
		Debug.Notification("" + n + " put back.")
	Else
		Debug.Notification("You have nothing that goes in it.")
	EndIf
EndFunction
