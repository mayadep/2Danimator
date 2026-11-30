extends Node2D
# Keys: Left/Right = walk, J/K/L = attack1/2/3. Attacks return to idle when finished.

@onready var sprite: AnimatedSprite2D = $Character
const SPEED := 220.0
var attacking := false


func _ready() -> void:
	sprite.animation_finished.connect(_on_animation_finished)
	sprite.play("idle")


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and not attacking:
		match event.keycode:
			KEY_J: _attack("attack1")
			KEY_K: _attack("attack2")
			KEY_L: _attack("attack3")


func _attack(anim: StringName) -> void:
	attacking = true
	sprite.play(anim)


func _on_animation_finished() -> void:
	attacking = false
	sprite.play("idle")


func _process(delta: float) -> void:
	if attacking:
		return
	var dir := Input.get_axis("ui_left", "ui_right")
	if dir != 0.0:
		sprite.flip_h = dir < 0.0
		position.x += dir * SPEED * delta
		if sprite.animation != "walk":
			sprite.play("walk")
	elif sprite.animation != "idle":
		sprite.play("idle")
