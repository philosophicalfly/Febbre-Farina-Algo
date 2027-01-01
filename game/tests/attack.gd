extends SceneTree
## Someone who means harm, for net-lab/lab/lab.py: one of the attacks below on --server HOST:PORT for
## --seconds, beside a race of others. Prints {"attack", "problems", ...}; the race is judged by the lab.
##   junk    random datagrams, and connections that send random messages
##   flood   connections that send well-formed messages without pause
##   silent  300 connections that never say who they are
##   places  five rooms of two that start races and never drive them
##   steal   --code: takes the seats of that room by guessing tokens

const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const Transport := preload("res://scripts/net/enet_transport.gd")


class Link:
	var net: Transport
	var peer := -1
	var up := false
	var dropped := false
	var heard := {} ## message type -> how many
	var dialled := 0

	func dial(address: String, port: int) -> void:
		net = Transport.new()
		peer = net.dial(address, port)
		up = false
		dialled += 1

	func poll() -> Array:
		var came: Array = []
		for ev: Array in net.poll():
			match ev[0]:
				"connect":
					up = true
					came.append({"type": "connect"})
				"disconnect":
					up = false
					dropped = true
				"data":
					var msg := Codec.decode(ev[2])
					heard[msg.get("type")] = heard.get(msg.get("type"), 0) + 1
					came.append(msg)
		return came

	func say(type: int, msg := {}) -> void:
		net.send(peer, Codec.encode(type, msg), true)

	func hello() -> void:
		say(P.Msg.HELLO, {"protocol": P.VERSION, "version": P.release(), "rules": P.RULES, "name": "MALLORY"})


var args := {}
var address := ""
var port := 0
var links: Array[Link] = []
var raw := PacketPeerUDP.new()
var problems: Array[String] = []
var sent := 0
var _until := 0
var _rng := Crypto.new()


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	for i in range(0, a.size() - 1, 2):
		args[a[i].substr(2)] = a[i + 1]
	address = IP.resolve_hostname(args["server"].get_slice(":", 0), IP.TYPE_IPV4)
	port = int(args["server"].get_slice(":", 1))
	raw.connect_to_host(address, port)
	_until = Time.get_ticks_msec() + int(args["seconds"]) * 1000
	for i in {"junk": 10, "flood": 15, "silent": 300, "places": 10, "steal": 5}[args["mode"]]:
		links.append(Link.new())
		links[i].dial(address, port)


func _process(_delta: float) -> bool:
	for link in links:
		for msg: Dictionary in link.poll():
			_heard(link, msg)
		if link.dropped and args["mode"] in ["junk", "flood", "steal"]:
			link.dropped = false
			link.net.close()
			link.dial(address, port) # and again
	match args["mode"]:
		"junk":
			for i in 40:
				raw.put_packet(_rng.generate_random_bytes(1 + randi() % 1200))
				sent += 1
			for link in links:
				if link.up:
					link.net.send(link.peer, _rng.generate_random_bytes(1 + randi() % 300), true)
		"flood":
			for link in links:
				for i in (20 if link.up else 0):
					sent += 1
					link.say(P.Msg.PING, {"client_ms": i})
					link.say(P.Msg.INPUT, {"tick": sent, "frames": PackedInt32Array([1, 2, 3])})
					link.say(P.Msg.SET, {"car": i % P.CARS, "colour": 0, "bots": 0, "state": 1, "loaded": 0})
		"steal":
			for link in links:
				if link.up:
					link.say(P.Msg.REJOIN, {"code": args["code"], "token": randi() << 32 | randi()})
					sent += 1
	if Time.get_ticks_msec() < _until:
		return false
	_judge()
	return true


func _heard(link: Link, msg: Dictionary) -> void:
	match msg.get("type"):
		"connect":
			if args["mode"] != "silent":
				link.hello()
			if args["mode"] == "places" and links.find(link) % 2 == 0:
				link.say(P.Msg.CREATE, {"bots": 0, "car": 0, "colour": 0, "flags": 0, "gems": 0})
		P.Msg.ROOM when args["mode"] == "places":
			var i := links.find(link)
			if i % 2 == 0 and msg["members"].size() == 1:
				links[i + 1].say(P.Msg.JOIN, {"code": msg["code"], "car": 0, "colour": 0, "gems": 0})
			elif i % 2 == 0 and msg["phase"] == P.Phase.LOBBY:
				link.say(P.Msg.START)
		P.Msg.TRACK:
			link.say(P.Msg.TRACK_READY, {"id": msg["id"], "ok": 1})


func _judge() -> void:
	var count := func(type: int) -> int: return links.filter(func(l: Link) -> bool: return l.heard.has(type)).size()
	var up := links.filter(func(l: Link) -> bool: return l.up).size()
	match args["mode"]:
		"silent":
			if up > 0:
				problems.append("%d silent connections are still open" % up)
		"places":
			if count.call(P.Msg.GRID) != 4: # two players in each of two races
				problems.append("%d players of one address got into races" % count.call(P.Msg.GRID))
		"steal":
			if count.call(P.Msg.ROOM) > 0:
				problems.append("got into the room")
	print(JSON.stringify({"attack": args["mode"], "problems": problems, "sent": sent, "up": up,
			"dialled": links.reduce(func(n: int, l: Link) -> int: return n + l.dialled, 0)}))
	for link in links:
		link.net.close()
