extends RefCounted
## ENet over UDP, for both ends. A later Steam transport offers the same calls.
## `poll()` returns [[event, peer_id, bytes], ...] with event "connect", "disconnect" or "data".

const P := preload("res://scripts/net/protocol.gd")

## Milliseconds without an answer before ENet gives a peer up. Long: a slow PC answers nothing while it
## builds a race's scene. Who has gone quiet in a race is noticed much earlier, by both ends themselves.
const TIMEOUT_MIN := 15000
const TIMEOUT_MAX := 30000

var host := ENetConnection.new()
var peers := {} ## peer id -> ENetPacketPeer
var _ids := {} ## ENetPacketPeer -> id
var _next := 1
var _open := false


## With `key` and `cert` files the traffic is DTLS, and clients must dial securely.
func listen(port: int, max_peers: int, key := "", cert := "") -> int:
	var err := host.create_host_bound("*", port, max_peers, P.CHANNELS)
	_open = err == OK
	if err != OK or cert == "":
		return err
	var k := CryptoKey.new()
	var c := X509Certificate.new()
	if k.load(key) != OK or c.load(cert) != OK:
		return ERR_FILE_CANT_OPEN
	return host.dtls_server_setup(TLSOptions.server(k, c))


## Client: returns the peer id of the server, or -1. `address` is an IP.
## With a `name` the traffic is DTLS, and the certificate must be for that name and from an authority
## the system trusts, or from `ca` (a certificate file) for a server of our own making.
func dial(address: String, port: int, name := "", ca := "") -> int:
	if host.create_host(1, P.CHANNELS) != OK:
		return -1
	_open = true
	if name != "":
		var chain: X509Certificate = null
		if ca != "":
			chain = X509Certificate.new()
			if chain.load(ca) != OK:
				return -1
		if host.dtls_client_setup(name, TLSOptions.client(chain)) != OK:
			return -1
	var peer := host.connect_to_host(address, port, P.CHANNELS)
	return -1 if peer == null else _register(peer)


func _register(peer: ENetPacketPeer) -> int:
	var id := _next
	_next += 1
	peers[id] = peer
	_ids[peer] = id
	return id


func send(id: int, data: PackedByteArray, reliable: bool) -> void:
	var peer: ENetPacketPeer = peers.get(id)
	if peer == null or peer.get_state() != ENetPacketPeer.STATE_CONNECTED:
		return
	peer.send(P.CH_RELIABLE if reliable else P.CH_FAST, data,
			ENetPacketPeer.FLAG_RELIABLE if reliable else ENetPacketPeer.FLAG_UNSEQUENCED)


func address_of(id: int) -> String:
	return peers[id].get_remote_address() if peers.has(id) else ""


func rtt_ms(id: int) -> int:
	return int(peers[id].get_statistic(ENetPacketPeer.PEER_ROUND_TRIP_TIME)) if peers.has(id) else 0


func poll() -> Array:
	if not _open:
		return []
	var out: Array = []
	for i in 2000: # a flood cannot hold the loop for ever
		var ev := host.service(0)
		var kind: int = ev[0]
		if kind == ENetConnection.EVENT_NONE or kind == ENetConnection.EVENT_ERROR:
			break
		var peer: ENetPacketPeer = ev[1]
		match kind:
			ENetConnection.EVENT_CONNECT:
				# never let ENet thin out unreliable packets when the ping wobbles
				peer.throttle_configure(5000, 32, 0)
				peer.set_timeout(32, TIMEOUT_MIN, TIMEOUT_MAX)
				var id: int = _ids[peer] if _ids.has(peer) else _register(peer)
				out.append(["connect", id, PackedByteArray()])
			ENetConnection.EVENT_DISCONNECT:
				if _ids.has(peer):
					var id: int = _ids[peer]
					_ids.erase(peer)
					peers.erase(id)
					out.append(["disconnect", id, PackedByteArray()])
			ENetConnection.EVENT_RECEIVE:
				var data := peer.get_packet()
				if _ids.has(peer):
					out.append(["data", _ids[peer], data])
	return out


func drop(id: int) -> void:
	if peers.has(id):
		peers[id].peer_disconnect_later()


func flush() -> void:
	if _open:
		host.flush()


func close() -> void:
	if not _open:
		return
	_open = false
	for p: ENetPacketPeer in peers.values():
		p.peer_disconnect_now()
	host.flush()
	host.destroy()
	peers.clear()
	_ids.clear()
