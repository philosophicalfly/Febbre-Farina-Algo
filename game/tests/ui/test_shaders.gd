extends RefCounted
## Headless runs compile no shaders, so a name used for both a uniform or varying and a function
## (as "light" once was, which left the High preset's roads flat grey) is looked for in the text.


func test_no_name_is_used_twice(t: Object) -> void:
	for path in _shaders("res://shaders"):
		var clash := _clash(_text(path))
		t.ok(clash == "", "%s: '%s' is both a variable and a function" % [path, clash])


func test_a_clash_is_found(t: Object) -> void:
	t.ok(_clash("uniform vec3 light = vec3(1.0);\nvoid light() {}") == "light", "the clash went unseen")


func _shaders(dir: String) -> PackedStringArray:
	var out := PackedStringArray()
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gdshader"):
			out.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		out.append_array(_shaders(dir.path_join(d)))
	return out


## The shader with its includes put in.
func _text(path: String) -> String:
	var text := FileAccess.get_file_as_string(path)
	for m in RegEx.create_from_string("#include\\s+\"([^\"]+)\"").search_all(text):
		text += "\n" + _text(m.get_string(1))
	return text


func _clash(text: String) -> String:
	var variables := {}
	for m in RegEx.create_from_string("(?m)^\\s*(?:(?:global|instance)\\s+)?(?:uniform|varying)\\s+(?:(?:flat|smooth|lowp|mediump|highp)\\s+)*\\w+\\s+(\\w+)").search_all(text):
		variables[m.get_string(1)] = true
	for m in RegEx.create_from_string("(?m)^\\w+\\s+(\\w+)\\s*\\(").search_all(text):
		if variables.has(m.get_string(1)):
			return m.get_string(1)
	return ""
