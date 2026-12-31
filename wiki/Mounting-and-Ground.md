# Mounting and ground

ChuckStick is half of an antenna. The other half is the ground under it: a vehicle body, radial wires or a second stick.

## The mount

- Use a mount with a **3/8"-24 female** thread that is insulated from its bracket. Many 3/8"-24 to SO-239 mounts are made this way.
- Take the small screw out of the adapter first, or it may stop the thread seating.
- Check that the thread does not reach the bottom of the hole before the lug is clamped.
- With a meter, check that the centre is **not** connected to the bracket.

## The ground

| Where | What to use |
|---|---|
| Parked car | The metal body, through a bonded mount. See [Mounting on a car](#mounting-on-a-car) |
| Balcony | Radial wires along the floor or railing. Try 2 to 4 for each band |
| Field | At least 4 radials on the ground, as long as you can manage up to a quarter wave |
| Dipole | Two sticks for the same band on a dipole mount, each tuned to the same length |

A quarter-wave radial is about **71 divided by the frequency in MHz**, in metres. That is about 5 m on 20 m. Radials lying on the ground do not need an exact length.

## Mounting on a car

![The car body as the other half of the antenna](../docs/images/car-mount.png)

**The car is the ground.** Its metal body does the job that radials do elsewhere. As current flows up the whip, an equal current must flow in the body. The body is the antenna's **counterpoise**, and it couples to the earth below through the air gap, like a large capacitor. The tyres insulate it, but that does not matter for radio signals. You do not need radial wires.

This only works if the mount is joined to the body by a short metal path. A mount held on by paint, plastic or rubber has no ground.

> **Parked use only.** The adapter shank and brass tube have not been tested at driving speed. Take the antenna off before you move the car.

### Choose the place

| Place | Good | Watch for |
|---|---|---|
| Roof, near the middle | Most even coverage | Height: about 2.25 m above the roof |
| Boot lid or tailgate edge | Easy to reach and bond | The lid needs its own strap to the body |
| Roof rack or rail | Strong clamp | Rails are often painted or insulated, so add a strap |
| Tow bar or bumper | Lowest and safest height | The body beside the coil absorbs power |

Keep the coil above the roofline or well away from the metalwork if you can.

### Fit and bond it

1. Clamp the bracket to solid **metal**. Plastic, glass-fibre and carbon panels do not work as a ground.
2. Find a body bolt or hidden edge close to the mount. Clean a small patch down to bare metal.
3. Join the **bracket** to that point with wide copper braid, as short as you can make it. Use a star washer, then cover the joint with grease or paint to stop rust.
4. If the mount is on a boot lid, bonnet or door, add a second braid from that panel to the main body. Hinges make a poor connection.
5. Check with a meter: bracket to body should be **under 1 ohm**, and the centre thread to body should be **open circuit**.
6. Screw the antenna in by hand until it clamps the lug.
7. Bring the coax in through a door seal without crushing it. Keep it away from airbags, pedals and moving parts. Add a choke near the mount.

Connecting to the battery's negative terminal is **not** a substitute for this strap. A long wire is a poor path for radio current.

### Magnet mounts

A magnet mount connects to the body only through the paint, like a small capacitor. That can be enough on 10 to 17 m. On 40 m and 80 m it is usually poor, so use a bonded mount there. Magnets also need a steel panel, not aluminium.

### Tune it on the car

Park in the open, close the doors and boot, and stand away from the car. Then follow the [tuning guide](Tuning.md). Moving the mount to another place on the same car means tuning again.

A car is small compared with the wavelength on 40 m and 80 m, so expect more ground loss and weaker signals there. If the SWR changes when you touch the car or coax, recheck the strap first.

## Common-mode current

If the SWR changes when you touch the coax, the coax has become part of the antenna. Add a choke at the feed point: several turns of the coax through a suitable ferrite ring.

## Wind

The hex shank and brass tube are the weak points. Take the antenna down in strong wind, and **do not drive with it fitted**.
