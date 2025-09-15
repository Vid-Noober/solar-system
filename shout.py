import tkinter as tk
from tkinter import ttk
import turtle
import math
import random
import time  # For tracking real elapsed time

# ----------------- Window Setup -----------------
root = tk.Tk()
root.title("Solar System with Turtle + Tkinter")
root.geometry("900x700")

# ----------------- Embed Turtle in Tkinter -----------------
canvas = tk.Canvas(root, width=800, height=600, bg="black")
canvas.pack()
screen = turtle.TurtleScreen(canvas)
screen.tracer(0)  # Manual updates for smooth animation
screen.bgcolor("black")

# ----------------- Controls -----------------
control_frame = ttk.Frame(root)
control_frame.pack(pady=5)

# Simulation speed
ttk.Label(control_frame, text="Speed:").pack(side=tk.LEFT, padx=5)
speed_var = tk.DoubleVar(value=1.0)  # 1.0 = real-time simulation
speed_scale = ttk.Scale(control_frame, from_=0.1, to=10.0,
                        variable=speed_var, orient=tk.HORIZONTAL, length=200)
speed_scale.pack(side=tk.LEFT, padx=5)

# Zoom factor
ttk.Label(control_frame, text="Zoom:").pack(side=tk.LEFT, padx=5)
zoom_var = tk.DoubleVar(value=1.0)
zoom_scale = ttk.Scale(control_frame, from_=0.5, to=3.0,
                       variable=zoom_var, orient=tk.HORIZONTAL, length=200)
zoom_scale.pack(side=tk.LEFT, padx=5)

# Show or hide paths
show_paths_var = tk.BooleanVar(value=True)
paths_check = ttk.Checkbutton(control_frame, text="Show Paths", variable=show_paths_var)
paths_check.pack(side=tk.LEFT, padx=5)

# ----------------- Sun -----------------
sun = turtle.RawTurtle(screen)
sun.hideturtle()
sun.shape("circle")
sun.color("yellow")
sun.shapesize(5)  # Make the Sun bigger
sun.penup()
sun.goto(0, 0)
sun.showturtle()

# ----------------- Planet Data -----------------
au_to_pixels = 150       # 1 AU in pixels
day_to_seconds = 1       # 1 simulation second = 1 day

planets = [
    {"name": "Mercury", "radius": 0.4, "orbit": 0.39*au_to_pixels,
     "angle": 0, "period": 88, "color": "gray",
     "distance_km": 57900000, "speed_kms": 47.87},
    {"name": "Venus", "radius": 0.7, "orbit": 0.72*au_to_pixels,
     "angle": 0, "period": 225, "color": "orange",
     "distance_km": 108200000, "speed_kms": 35.02},
    {"name": "Earth", "radius": 0.9, "orbit": 1.0*au_to_pixels,
     "angle": 0, "period": 365.25, "color": "blue",
     "distance_km": 149600000, "speed_kms": 29.78},
]

moon = {"radius": 0.3, "orbit": 0.00257*au_to_pixels*20, "angle": 0,
        "period": 27.32, "color": "white"}

# Attach turtles for planets and paths
for p in planets:
    # Planet turtle
    t = turtle.RawTurtle(screen)
    t.shape("circle")
    t.color(p["color"])
    t.shapesize(p["radius"])
    t.penup()
    p["turtle"] = t
    # Angular speed in radians per day
    p["speed"] = 2*math.pi / p["period"]

    # Path turtle
    path_t = turtle.RawTurtle(screen)
    path_t.hideturtle()
    path_t.color(p["color"])
    path_t.penup()
    p["path_t"] = path_t

# Moon turtle
moon_t = turtle.RawTurtle(screen)
moon_t.shape("circle")
moon_t.color(moon["color"])
moon_t.shapesize(moon["radius"])
moon_t.penup()
moon["turtle"] = moon_t
moon["speed"] = 2*math.pi / moon["period"]

# Label turtles for planet info
for p in planets:
    p["label_t"] = turtle.RawTurtle(screen)
    p["label_t"].hideturtle()
    p["label_t"].color("white")
    p["label_t"].penup()

# ----------------- Paths -----------------
paths = {p["name"]: [] for p in planets}

# ----------------- Stars -----------------
star_t = turtle.RawTurtle(screen)
star_t.hideturtle()
star_t.color("white")
star_t.penup()
for _ in range(100):
    x, y = random.randint(-400, 400), random.randint(-300, 300)
    star_t.goto(x, y)
    star_t.dot(2)

# ----------------- Time Tracking -----------------
last_time = time.time()  # Real world start time
simulation_day = 0       # Track elapsed simulation days

# ----------------- Main Update Function -----------------
def update_simulation():
    global last_time, simulation_day
    zoom = zoom_var.get()
    speed_mult = speed_var.get()
    show_paths = show_paths_var.get()

    # Calculate elapsed real time
    current_time = time.time()
    dt = current_time - last_time  # seconds since last update
    last_time = current_time

    # Convert real time to simulation days
    simulation_day += dt * speed_mult

    for p in planets:
        # Update angle
        p["angle"] += p["speed"] * dt * speed_mult

        # Orbital coordinates (AU in pixels before zoom)
        ox = p["orbit"] * math.cos(p["angle"])
        oy = p["orbit"] * math.sin(p["angle"])

        # Screen coords with zoom
        px = ox * zoom
        py = oy * zoom

        # Move planet
        p["turtle"].goto(px, py)

        # Save orbital coords for path (keep all points)
        paths[p["name"]].append((ox, oy))

        # Redraw path connected
        p["path_t"].clear()
        if show_paths and paths[p["name"]]:
            first_x, first_y = paths[p["name"]][0]
            p["path_t"].penup()
            p["path_t"].goto(first_x * zoom, first_y * zoom)
            p["path_t"].pendown()
            for ox_p, oy_p in paths[p["name"]][1:]:
                p["path_t"].goto(ox_p * zoom, oy_p * zoom)

        # Update label with name, distance, speed
        p["label_t"].clear()
        p["label_t"].goto(px + 15, py + 15)
        p["label_t"].write(
            f"{p['name']}\n{p['distance_km']:,} km\n{p['speed_kms']} km/s",
            align="left", font=("Arial", 8, "normal")
        )

        # Moon orbiting Earth
        if p["name"] == "Earth":
            moon["angle"] += moon["speed"] * dt * speed_mult
            mx = px + moon["orbit"] * math.cos(moon["angle"]) * zoom
            my = py + moon["orbit"] * math.sin(moon["angle"]) * zoom
            moon["turtle"].goto(mx, my)

    screen.update()
    root.after(50, update_simulation)

# ----------------- Start Simulation -----------------
update_simulation()
root.mainloop()
