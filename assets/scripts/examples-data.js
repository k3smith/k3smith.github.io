// examples-data.js: single source of truth for worked-example indexes and sidebars.
// Mirrors demos-data.js. Copy to k3smith.github.io/assets/scripts/examples-data.js
// To add a worked example: add an entry to the appropriate module's `examples` array.

const EXAMPLE_COURSES = [
  {
    id: 'met320',
    name: 'MET 320: Machine Elements',
    term: 'ODU',
    index: '/examples/met320/index.html',
    modules: [
      {
        number: 1,
        title: 'Design Process & Materials',
        examples: [
          {
            file: 'M01-WE1A-ConvertToSI.html',
            name: 'Worked Example 1.1-A: Converting shaft properties to SI',
            description: 'Steps through the 7-step engineering process to convert area, section modulus, moment of inertia, and torque to SI units.',
          },
        ],
      },
      {
        number: 2,
        title: 'Stress Analysis & Static Design',
        examples: [
          {
            file: 'M02-WE22A-tension.html',
            name: 'Worked Example 2.2-A: Round bar in tension',
            description: 'Finds axial stress and the safety factor for a round bar in tension using the 7-step process.',
          },
          {
            file: 'M02-WE22B-clevis-pin.html',
            name: 'Worked Example 2.2-B: Clevis pin in double shear and bearing',
            description: 'Checks a clevis pin in double shear and the leg in bearing, and identifies which mode governs.',
          },
          {
            file: 'M02-WE23A-torsion.html',
            name: 'Worked Example 2.3-A: Shaft torque and shear stress',
            description: 'Finds transmitted torque, torsional shear stress, and the shear safety factor for a solid shaft.',
          },
          {
            file: 'M02-WE23B-angle-of-twist.html',
            name: 'Worked Example 2.3-B: Angle of twist of a shaft',
            description: 'Computes the angle of twist and twist rate, and compares them to the 1 degree per meter guideline.',
          },
          {
            file: 'M02-WE24A-bending-diameter.html',
            name: 'Worked Example 2.4-A: Bending stress and diameter selection',
            description: 'Checks a simply supported beam in bending, then sizes the diameter for a target safety factor.',
          },
          {
            file: 'M02-WE24B-cantilever.html',
            name: 'Worked Example 2.4-B: Cantilever bracket',
            description: 'Finds bending stress and safety factor for a cantilever bracket and compares section efficiency.',
          },
          {
            file: 'M02-WE25A-deflection.html',
            name: 'Worked Example 2.5-A: Simply supported shaft deflection',
            description: 'Checks midspan deflection against an L/1000 limit and sizes the shaft up to comply.',
          },
          {
            file: 'M02-WE25B-superposition.html',
            name: 'Worked Example 2.5-B: Superposition of two loads',
            description: 'Adds two off-center load deflections by superposition and checks the stiffness limit.',
          },
          {
            file: 'M02-WE26A-stress-concentration.html',
            name: 'Worked Example 2.6-A: Stepped shaft with a shoulder fillet',
            description: 'Applies a stress-concentration factor at a shoulder fillet to find peak stress and static N.',
          },
          {
            file: 'M02-WE27A-stress-element.html',
            name: 'Worked Example 2.7-A: Setting up the stress element for a shaft',
            description: 'Builds the combined bending-plus-torsion stress element at the critical surface point.',
          },
          {
            file: 'M02-WE28A-mohrs-circle.html',
            name: "Worked Example 2.8-A: Mohr's circle for the shaft",
            description: "Constructs Mohr's circle to find principal stresses and maximum shear from a stress element.",
          },
          {
            file: 'M02-WE29A-von-mises.html',
            name: 'Worked Example 2.9-A: Complete static design check for a shaft',
            description: 'Runs the full von Mises static design check with Kt and redesigns the shaft to pass.',
          },
        ],
      },
      {
        number: 3,
        title: 'Fatigue & Power Transmission',
        examples: [
          {
            file: 'M03-WE31A-fluctuating-stress.html',
            name: 'Worked Example 3.1-A: Characterizing a Fully Reversed Stress State',
            description: 'Splits a reversed bending cycle into mean and alternating stress, finds the stress ratio, and estimates the unmodified endurance limit.',
          },
          {
            file: 'M03-WE32A-marin-factors.html',
            name: 'Worked Example 3.2-A: Applying Marin Factors and Kf',
            description: 'Applies the Marin modifying factors and the fatigue notch factor to find the corrected endurance limit and effective alternating stress.',
          },
          {
            file: 'M03-WE13A-fatigue-design.html',
            name: 'Worked Example 3.1-3.3: Complete Fatigue Design of a Rotating Shaft',
            description: 'Full fatigue workflow: characterize the reversed stress, apply Marin factors and Kf, run the Goodman and yield checks, and redesign.',
          },
          {
            file: 'M03-WE34A-belt-kinematics.html',
            name: 'Worked Example 3.4-A: V-Belt Drive Kinematics',
            description: 'Finds output speed, belt speed, belt length, and arc of contact for an open V-belt drive.',
          },
          {
            file: 'M03-WE35A-belt-selection.html',
            name: 'Worked Example 3.5-A: V-Belt Drive Selection',
            description: 'Sizes a V-belt drive: design power, sheave pair, belt speed, arc of contact, and number of belts.',
          },
          {
            file: 'M03-WE36A-chain-drive.html',
            name: 'Worked Example 3.6-A: Roller Chain Drive Design',
            description: 'Designs an ANSI #50 roller chain drive: tooth counts, sprocket diameters, chain length, speed, and lubrication type.',
          },
          {
            file: 'M03-WE37A-wire-rope.html',
            name: 'Worked Example 3.7-A: Hoist Wire Rope Selection',
            description: 'Selects a 6x19 wire rope for a hoist and checks both rope strength and the minimum sheave diameter.',
          },
        ],
      },
      {
        number: 4,
        title: 'Gears',
        examples: [
          {
            file: 'M04-WE41A-gear-type-selection.html',
            name: 'Worked Example 4.1-A: Gear Type Selection',
            description: 'Matches three drives to the right gear family (spur, bevel, worm) by shaft orientation, speed ratio, and packaging.',
          },
          {
            file: 'M04-WE42A-gear-dimensions.html',
            name: 'Worked Example 4.2-A: Spur Gear Dimensions (US System)',
            description: 'Finds pitch diameters, tooth proportions, face-width range, center distance, and velocity ratio for a diametral-pitch spur pair.',
          },
          {
            file: 'M04-WE43A-gear-train.html',
            name: 'Worked Example 4.3-A: Double-Reduction Gear Train Design',
            description: 'Designs a two-stage compound spur gear train to a 16:1 target using equal ratio splits and integer tooth counts.',
          },
          {
            file: 'M04-WE45A-gear-forces.html',
            name: 'Worked Example 4.5-A: Forces on a Spur Gear Pair',
            description: 'Computes pitch-line speed, torque, and the transmitted, radial, and normal tooth forces for the running design example.',
          },
          {
            file: 'M04-WE46A-bending-stress.html',
            name: 'Worked Example 4.6-A: Bending Stress Check',
            description: 'Runs the simplified AGMA bending stress (J, Ko, Kv) and finds the minimum hardness and safety factor for the pinion.',
          },
          {
            file: 'M04-WE47A-contact-stress.html',
            name: 'Worked Example 4.7-A: Contact Stress and Material Specification',
            description: 'Computes the AGMA contact (pitting) stress, shows contact governs, and specifies the governing through-hardened hardness.',
          },
        ],
      },
      {
        number: 5,
        title: 'Helical & Bevel Gears, Keys & Couplings',
        examples: [
          {
            file: 'M05-WE51A-helical-forces.html',
            name: 'Worked Example 5.1-A: Forces on a Helical Gear Pair',
            description: 'Finds the transverse geometry, pitch-line speed, torque, and the tangential, radial, and axial (thrust) forces on a helical gear pair.',
          },
          {
            file: 'M05-WE52A-helical-stress.html',
            name: 'Worked Example 5.2-A: Helical Gear Stress and Material',
            description: 'Runs the simplified AGMA bending and contact stresses (J from Fig. 10-6, I from Table 10-1) and specifies the governing hardness.',
          },
          {
            file: 'M05-WE53A-bevel-forces.html',
            name: 'Worked Example 5.3-A: Bevel Gear Geometry and Forces',
            description: 'Finds the pitch cone angles, cone distance, average pitch diameter, and the three pinion forces, and applies the 90-degree swap rule.',
          },
          {
            file: 'M05-WE55A-parallel-key.html',
            name: 'Worked Example 5.5-A: Parallel Key Design',
            description: 'Selects an ANSI B17.1 key, identifies the weakest member, and finds the minimum key length from shear and bearing.',
          },
          {
            file: 'M05-WE55B-parallel-key-si.html',
            name: 'Worked Example 5.5-B: Parallel Key Design (SI, rectangular)',
            description: 'Sizes a standard SI metric key (rectangular, H < W) and shows that bearing governs the length — the metric counterpart to 5.5-A.',
          },
        ],
      },
      {
        number: 6,
        title: 'Shaft Design & Bearings',
        examples: [
          {
            file: 'M06-WE61A-shaft-forces.html',
            name: 'Worked Example 6.1-A: Forces on the Project Shaft',
            description: 'Computes the transmitted torque and the spur-gear and V-belt forces the shaft carries — the inputs to the entire shaft analysis.',
          },
          {
            file: 'M06-WE62A-two-plane-bending.html',
            name: 'Worked Example 6.2-A: Two-Plane Bending, Reactions and Moments',
            description: 'Resolves the gear and belt loads into vertical- and horizontal-plane reactions and moments, then combines them into resultant moments, the critical section, and resultant bearing loads.',
          },
          {
            file: 'M06-WE63A-design-stresses.html',
            name: 'Worked Example 6.3-A: Endurance Limit and Stress Concentration',
            description: 'Selects a shaft material and builds the corrected endurance limit by Mott §5-6 (sn from Fig. 5-11, plus C_m, C_st, C_R, C_s) and the keyseat Kt.',
          },
          {
            file: 'M06-WE64A-shaft-diameter.html',
            name: 'Worked Example 6.4-A: Minimum Shaft Diameter at the Critical Section',
            description: 'Applies Mott Eq. 12-24 to the two-plane bending moments and transmitted torque to size the minimum shaft diameter at the critical (sheave) section and round up to a standard size.',
          },
          {
            file: 'M06-WE65A-shaft-geometry.html',
            name: 'Worked Example 6.5-A: Complete Stepped-Shaft Specification',
            description: 'Turns the Ø40 body diameter into a full stepped-shaft spec: bearing seats, locating shoulders and fillets, ANSI B17.1 keyseats, and surface finishes.',
          },
          {
            file: 'M06-WE67A-bearing-selection.html',
            name: 'Worked Example 6.7-A: Rolling-Contact Bearing Selection',
            description: 'Finds the equivalent radial load and required dynamic capacity for a 20,000-h design life, selects a deep-groove ball bearing, and verifies its L10 life.',
          },
          {
            file: 'M06-WE68A-plain-bearing-pv.html',
            name: 'Worked Example 6.8-A: Boundary-Lubricated Plain Bearing (pV method)',
            description: 'Checks pressure, surface speed, and the pV factor for a filled-PTFE bushing against the Mott Table 16-1 limits and resizes the bearing length to pass.',
          },
        ],
      },
      {
        number: 7,
        title: 'Tolerances, Fits & Fasteners',
        examples: [
          {
            file: 'M07-WE72A-rc5-limits.html',
            name: 'Worked Example 7.2-A: RC5 Clearance Fit Limits',
            description: 'Reads Mott Table 13-3 to convert RC5 deviations into hole and shaft limit dimensions at a 2.000 in nominal, then finds the minimum (allowance) and maximum assembly clearance.',
          },
          {
            file: 'M07-WE73A-fn2-limits.html',
            name: 'Worked Example 7.3-A: FN2 Interference Fit Limits',
            description: 'Reads Mott Table 13-4 (1.97-2.56 in band) to convert FN2 deviations into hole and shaft limits, and finds the minimum and maximum interference that feed the Page 7.4 stress analysis.',
          },
          {
            file: 'M07-WE74A-press-fit.html',
            name: 'Worked Example 7.4-A: Force-Fit (Press-Fit) Stress Analysis',
            description: 'Applies Mott Eqs. 13-2, 13-4, 13-5 to find the interface pressure and hub bore hoop stress for the FN2 press fit, checks the friction torque capacity, and applies the hub-end stress-concentration factor.',
          },
          {
            file: 'M07-WE76A-bolt-preload.html',
            name: 'Worked Example 7.6-A: Bolt Preload and Tightening Torque',
            description: 'Finds the tensile stress area (Mott Eq. 19-1), proof load, clamping preload (75% of proof), and tightening torque (Eq. 19-3) for a 5/16-18 UNC Grade 5 bolt.',
          },
          {
            file: 'M07-WE77A-bolted-joint.html',
            name: 'Worked Example 7.7-A: Bolted Joint Under External Load',
            description: 'Applies Mott Eqs. 19-8 and 19-9 to find the bolt force and stress, the remaining clamp force, and the joint separation load with its design factor under an external separating load.',
          },
        ],
      },
      {
        number: 8,
        title: 'Springs',
        examples: [
          {
            file: 'M08-WE81A-compression-geometry.html',
            name: 'Worked Example 8.1-A: Compression Spring Geometry and Forces',
            description: 'Converts the valve-spring wire and coil geometry into index, OD/ID, total coils, and solid length, then uses the spring rate to find the installed, operating, and solid forces.',
          },
          {
            file: 'M08-WE82A-compression-stress-buckling.html',
            name: 'Worked Example 8.2-A: Compression Spring Stress and Buckling Check',
            description: 'Finds the Wahl factor and operating shear stress, compares to the Fig. 18-9 design stress, checks the solid-length set condition, and checks buckling with Fig. 18-15.',
          },
          {
            file: 'M08-WE83A-compression-design.html',
            name: 'Worked Example 8.3-A: Compression Spring Design (Mott Method 1)',
            description: 'Runs Mott Method 1 to design a bore-guided die spring: spring rate and free length, trial wire from Eq. 18-7, actual stress and coils, and the fit, set, and buckling checks.',
          },
          {
            file: 'M08-WE84A-extension-hooks.html',
            name: 'Worked Example 8.4-A: Extension Spring Body and Hook Stresses',
            description: 'Checks the coil-body shear and the two extension-spring hook stresses (Point A bending via Fig. 18-25, Point B torsion via Fig. 18-9) and shows the hooks govern over the body.',
          },
        ],
      },
    ],
  },
  {
    id: 'met475',
    name: 'MET 475: Marine Engineering I',
    term: 'ODU',
    index: '/examples/met475/index.html',
    modules: [
      {
        number: 2,
        title: 'Steam Plants I: Boilers, Combustion & Steam Generation',
        examples: [
          {
            file: 'M02-WE1-CombustionAir.html',
            name: 'Worked Example 2.1: Combustion Air and Air-Fuel Ratio',
            description: 'Seven-step solution: stoichiometric air, actual air flow with excess air, and a forced-draft fan capacity check.',
          },
          {
            file: 'M02-WE2-SteamHeatBalance.html',
            name: 'Worked Example 2.2: Steam Heat Balance and Output',
            description: 'Seven-step solution: heat to steam from fuel and efficiency, steam output, and a check against plant demand.',
          },
        ],
      },
    ],
  },
  {
    id: 'met476',
    name: 'MET 476: Marine Engineering II',
    term: 'ODU',
    index: '/examples/met476/index.html',
    modules: [
      {
        number: 5,
        title: 'Shipboard Electrical Machines and Power',
        examples: [
          {
            file: 'M05-WE1-LightingTransformer.html',
            name: 'Worked Example 5.1: Lighting Transformer',
            description: 'Seven-step solution: size a 480 V to 208Y/120 V transformer for 120 V loads and find its primary and secondary currents.',
          },
          {
            file: 'M05-WE2-LoadAnalysis.html',
            name: 'Worked Example 5.2: Electrical Load Analysis and Generator Selection',
            description: 'Seven-step solution: design load by operating condition, generator sets running, and sets installed under 46 CFR 111.10-4.',
          },
          {
            file: 'M05-WE3-MotorStart.html',
            name: 'Worked Example 5.3: Starting the Bow Thruster Motor',
            description: 'Seven-step solution: starting kVA and voltage dip for four starters, checked against the ABS 15 % limit.',
          },
        ],
      },
      {
        number: 6,
        title: 'Steering Gear, Actuators, and Governors',
        examples: [
          {
            file: 'M06-WE1-RudderTorque.html',
            name: 'Worked Example 6.1: Rudder Torque',
            description: 'Seven-step solution: IACS UR S10 rudder force and torque ahead and astern, a Tupper check, and stock diameter.',
          },
          {
            file: 'M06-WE2-SteeringGear.html',
            name: 'Worked Example 6.2: Steering Gear and Pump Sizing',
            description: 'Seven-step solution: rotary vane gear, working pressure, pump flow for the 28 s rule, and motor size.',
          },
          {
            file: 'M06-WE3-ValveActuator.html',
            name: 'Worked Example 6.3: Pneumatic Valve Actuator',
            description: 'Seven-step solution: diaphragm forces, spring rate and preload, and the fail-closed check.',
          },
          {
            file: 'M06-WE4-DroopLoadSharing.html',
            name: 'Worked Example 6.4: Droop Load Sharing',
            description: 'Seven-step solution: load split and bus frequency for two sets in droop, the ABS check, and corrected speed settings.',
          },
        ],
      },
      {
        number: 7,
        title: 'Marine Piping and Pump Systems',
        examples: [
          {
            file: 'M07-WE1-PipeLosses.html',
            name: 'Worked Example 7.1: Pipe Sizing and Losses',
            description: 'Seven-step solution: size suction and discharge lines and find friction and minor losses.',
          },
          {
            file: 'M07-WE2-OperatingPoint.html',
            name: 'Worked Example 7.2: System Curve and Operating Point',
            description: 'Seven-step solution: static head, system curve, and pump operating point at design and light draft.',
          },
          {
            file: 'M07-WE3-NPSH.html',
            name: 'Worked Example 7.3: NPSH at Design and Light Draft',
            description: 'Seven-step solution: NPSH available against 1.25 NPSH required for two pumps at two drafts.',
          },
          {
            file: 'M07-WE4-ParallelAndSpeed.html',
            name: 'Worked Example 7.4: Parallel Pumps and Speed Change',
            description: 'Seven-step solution: one pump, two in parallel, and the speed that gives the design flow.',
          },
        ],
      },
    ],
  },
  {
    id: 'mfet410',
    name: 'MFET 410: Computer Numerical Control in Production',
    term: 'ODU',
    index: '/examples/mfet410/index.html',
    modules: [
      {
        number: 1,
        title: 'The CNC Machine as an Engineered System',
        examples: [
          {
            file: 'M01-WE11A-feedback-loop.html',
            name: 'Worked Example 1.1-A: What the Feedback Loop Can See',
            description: 'Encoder resolution vs. command increment vs. 27.6 µm of ballscrew growth a semi-closed loop cannot see; what a linear scale changes.',
          },
          {
            file: 'M01-WE12A-iso230-2-test.html',
            name: 'Worked Example 1.2-A: Reading an ISO 230-2 Positioning Test',
            description: 'Computes B, R, R↑, A, and E from laser test data, judges acceptance, and shows why a one-direction approach helps.',
          },
          {
            file: 'M01-WE13A-where-errors-land.html',
            name: 'Worked Example 1.3-A: Where Does Each Error Land?',
            description: 'Sizes and classifies Abbe, spindle thermal, and tool deflection errors and finds the sensitive direction of each.',
          },
          {
            file: 'M01-WE14A-error-budget.html',
            name: 'Worked Example 1.4-A: Can the VMC-R1 Hold This Tolerance?',
            description: 'Two-pass error budget for a 240 ± 0.010 mm bore center distance: systematic sum, RSS of random terms, conditions.',
          },
          {
            file: 'M01-WE15A-ballbar-diagnosis.html',
            name: 'Worked Example 1.5-A: Diagnosing a Ballbar Plot',
            description: 'Reads squareness and backlash from CW/CCW ballbar traces and decides whether a pocket can be cut.',
          },
          {
            file: 'M01-SIM-ballbar-error-budget.html',
            kind: 'simulator',
            name: 'Module 1 Simulator: Ballbar Diagnosis and Error Budget',
            description: 'Interactive ballbar with adjustable machine errors and three mystery machines, plus an editable RSS error budget.',
          },
        ],
      },
      {
        number: 2,
        title: 'Material Removal Physics',
        examples: [
          {
            file: 'M02-WE21A-chip-formation.html',
            name: 'Worked Example 2.1-A: Reading a Chip',
            description: 'Chip thickness ratio, Merchant shear angle, and shear strain for 1018 steel, with a built-up-edge diagnosis.',
          },
          {
            file: 'M02-WE22A-cutting-force.html',
            name: 'Worked Example 2.2-A: Cutting Force from Specific Cutting Force',
            description: 'Kienzle model for 4140: chip thickness, specific cutting force with rake correction, cutting force and power, checked by specific energy.',
          },
          {
            file: 'M02-WE23A-spindle-feasibility.html',
            name: 'Worked Example 2.3-A: Can the TC-R1 Make This Cut?',
            description: 'Torque and power against the spindle curve at two diameters: why large diameters are torque-limited.',
          },
          {
            file: 'M02-WE24A-taylor-tool-life.html',
            name: 'Worked Example 2.4-A: From Two Tests to a Tool-Change Plan',
            description: 'Taylor n and C from two tool-life tests, life at production speed, and insert edges per lot.',
          },
          {
            file: 'M02-WE25A-edm-or-mill.html',
            name: 'Worked Example 2.5-A: EDM or Mill?',
            description: 'Sinker EDM removal-rate estimate for a sharp-cornered pocket in hardened D2, and the process decision.',
          },
        ],
      },
      {
        number: 3,
        title: 'Machining Economics and Optimization',
        examples: [
          {
            file: 'M03-WE31A-cycle-time.html',
            name: 'Worked Example 3.1-A: Cycle Time for the Shaft Job',
            description: 'Handling, machining, and tool-change share of the cycle for a 4140 shaft at 160 m/min.',
          },
          {
            file: 'M03-WE32A-cost-per-part.html',
            name: 'Worked Example 3.2-A: Cost per Part for the Shaft Job',
            description: 'Cost per part split into handling, cutting, tooling, and setup, with lot-size effect.',
          },
          {
            file: 'M03-WE33A-min-cost-max-rate.html',
            name: 'Worked Example 3.3-A: Minimum Cost or Maximum Production Rate?',
            description: 'Gilbert optima: tool life and cutting speed for minimum cost and maximum rate, compared.',
          },
          {
            file: 'M03-WE34A-constraint-set.html',
            name: 'Worked Example 3.4-A: When a Constraint Sets the Speed',
            description: 'Constraint set for 7075 roughing on an 11 kW lathe: the power limit binds and sets the speed.',
          },
          {
            file: 'M03-WE35A-sensitivity.html',
            name: 'Worked Example 3.5-A: How Much Does the Optimum Matter?',
            description: 'Cost penalty for running off the optimum, and how the optimum moves with tool price.',
          },
        ],
      },
      {
        number: 4,
        title: 'Programming as Engineering',
        examples: [
          {
            file: 'M04-WE41A-work-offsets.html',
            name: 'Worked Example 4.1-A: Setting the Offsets for SPH-410 OP30',
            description: 'G54 from probe readings, the tool length stack, and a travel check for every OP30 tool on the VMC-R1.',
          },
          {
            file: 'M04-WE42A-tool-nose-radius.html',
            name: 'Worked Example 4.2-A: What the Tool Nose Leaves on a Taper and an Arc',
            description: 'The imaginary tool tip error on a 14 degree taper and an R5 arc, and why G42 fixes it.',
          },
          {
            file: 'M04-WE43A-compensation-strategy.html',
            name: 'Worked Example 4.3-A: Which Compensation Mode for Two Milled Flats?',
            description: 'In computer, In control, and Wear compensation after a cutter regrind, and the first-part size correction.',
          },
          {
            file: 'M04-WE44A-drilling-cycles.html',
            name: 'Worked Example 4.4-A: Drilling Cycles for the SPH-410 Holes',
            description: 'Z, R, Q, and P words for spot, drill, counterbore, and ream cycles, and the G98 or G99 decision next to the hub.',
          },
          {
            file: 'M04-WE44B-lathe-cycles.html',
            name: 'Worked Example 4.4-B: G96, G71, and G76 on the SPH-410 Hub',
            description: 'Constant surface speed and the G50 clamp, G71 roughing passes, and the G76 words for an M90 x 2 thread.',
          },
          {
            file: 'M04-WE45A-bolt-circle-macro.html',
            name: 'Worked Example 4.5-A: A Bolt-Circle Macro That Generalizes',
            description: 'A Fanuc Macro B bolt circle with arguments, a WHILE loop, and an alarm trap, traced for the SPH-410 and a family part.',
          },
          {
            file: 'M04-WE46A-verification-against-intent.html',
            name: 'Worked Example 4.6-A: Verification Finds a Holder Collision',
            description: 'The verification chain on the SPH-410 counterbores: a holder that cannot reach, the stick-out needed, and its cost.',
          },
        ],
      },
      {
        number: 5,
        title: 'Multi-Axis Motion',
        examples: [
          {
            file: 'M05-WE51A-trunnion-reach.html',
            name: 'Worked Example 5.1-A: Can the Trunnion Reach It?',
            description: 'Reach cone of a B/C trunnion on the SPH-410, an unreachable feature, and the swing clearance before a tilt.',
          },
          {
            file: 'M05-WE52A-tool-axis-vector.html',
            name: 'Worked Example 5.2-A: From the Oil Port to B and C',
            description: 'Tool axis vector from tilt and turn, both B and C solutions, and the one the axis limits allow.',
          },
          {
            file: 'M05-WE53A-rtcp-position-budget.html',
            name: 'Worked Example 5.3-A: Where the Port Lands, and What Moves It',
            description: 'Machine position of a tilted feature and its position budget, with and without a dynamic work offset.',
          },
          {
            file: 'M05-WE54A-singularity.html',
            name: 'Worked Example 5.4-A: Passing Near the Singularity',
            description: 'C-axis speed demanded near B0, the feed the machine can hold, and the minimum tilt that avoids it.',
          },
          {
            file: 'M05-WE55A-programmed-vs-achieved.html',
            name: 'Worked Example 5.5-A: Programmed Versus Achieved Motion',
            description: 'Following error, contour error, corner rounding, and rotary rim speed on the VMC-R1.',
          },
        ],
      },
      {
        number: 6,
        title: 'Workholding, Setup, and Datum Strategy',
        examples: [
          {
            file: 'M06-WE61A-flats-clamping.html',
            name: 'Worked Example 6.1-A: What Holds the Part While the Flats Are Cut?',
            description: 'Locators versus friction in OP30: the flats cutter torque about the bore pin, the clamp force it needs, and the strap clamps that provide it.',
          },
          {
            file: 'M06-WE61B-grip-at-speed.html',
            name: 'Worked Example 6.1-B: How Much Grip Is Left at Speed?',
            description: 'Chuck grip lost to centrifugal force under G96, checked across a facing pass, and the safe G50.',
          },
          {
            file: 'M06-WE62A-flange-deflection.html',
            name: 'Worked Example 6.2-A: Clamp Over the Support',
            description: 'Flange bending under strap clamps for three supports, and what it does to a counterbore depth.',
          },
          {
            file: 'M06-WE63A-datum-transfer.html',
            name: 'Worked Example 6.3-A: Carrying a Datum From One Setup to the Next',
            description: 'Perpendicularity lost when a datum moves between lathe setups, the chip a seat can tolerate, and the same-setup alternative.',
          },
          {
            file: 'M06-WE63B-counterbore-datum.html',
            name: 'Worked Example 6.3-B (Work Along): Cut the Depth From Its Own Datum',
            description: 'SPH-410 counterbore depth from face E: the error budget with Z0 on face A, probing face E into G55, and where to probe.',
          },
          {
            file: 'M06-WE64A-probing-budget.html',
            name: 'Worked Example 6.4-A: Probe the Bore or Trust the Pin?',
            description: 'Dowel position budget with a probed bore versus a locating pin with H7/g6 clearance.',
          },
          {
            file: 'M06-WE65A-setup-sheet-review.html',
            name: 'Worked Example 6.5-A: Could a Stranger Set It Up?',
            description: 'A setup sheet reviewed for guesses, conflicts, and missing items, ranked by severity, and revised.',
          },
        ],
      },
      {
        number: 7,
        title: 'Machining Dynamics and Stability',
        examples: [
          {
            file: 'M07-WE71A-tap-test.html',
            name: 'Worked Example 7.1-A: From a Tap Test to a Model',
            description: 'Natural frequency, damping, and stiffness of a boring bar by peak picking, checked against the real part of the FRF.',
          },
          {
            file: 'M07-WE72A-limiting-depth.html',
            name: 'Worked Example 7.2-A: How Deep Before It Chatters?',
            description: 'The limiting depth of cut for a boring bar in 316L from the tap test and the Kienzle force model.',
          },
          {
            file: 'M07-WE73A-lobe-diagram.html',
            name: 'Worked Example 7.3-A: Drawing the Lobes',
            description: 'Stability lobes for a 3-flute end mill in 6061, the floor, and the best pocket below 12,000 rpm.',
          },
          {
            file: 'M07-WE74A-selecting-speed-depth.html',
            name: 'Worked Example 7.4-A: Where Should the Spindle Run?',
            description: 'Removal rate and spindle power in a lobe pocket against a lower speed, and when speed is not a stability lever.',
          },
          {
            file: 'M07-WE75A-chatter-or-forced.html',
            name: 'Worked Example 7.5-A: Chatter or Forced Vibration?',
            description: 'Diagnosing a vibration from its spectrum, and the chatter mark spacing on a bored surface.',
          },
        ],
      },
      {
        number: 8,
        title: 'Capability and Verification',
        examples: [
          {
            file: 'M08-WE81A-capability.html',
            name: 'Worked Example 8.1-A: Is the Journal Capable?',
            description: 'Stability from an individuals chart, Cp and Cpk with a lower confidence bound, and the centering decision.',
          },
          {
            file: 'M08-WE82A-designed-study.html',
            name: 'Worked Example 8.2-A: Which Factors Move the Size?',
            description: 'A 2 x 2 factorial with replicates: coefficients, which effects are real, and the settings and offset that center the process.',
          },
          {
            file: 'M08-WE83A-tolerance-allocation.html',
            name: 'Worked Example 8.3-A: From the Error Budget to Cpk',
            description: 'The error budget as a prediction of capability, and tolerance allocation run backwards from a Cpk target.',
          },
          {
            file: 'M08-WE84A-cmm-plan.html',
            name: 'Worked Example 8.4-A: Planning the CMM Check',
            description: 'Datum setup, sampling, test uncertainty ratio, gauge share, and the ISO 14253-1 acceptance zone.',
          },
          {
            file: 'M08-WE85A-closing-the-loop.html',
            name: 'Worked Example 8.5-A: Closing the Loop on Thermal Drift',
            description: 'A probing and MTConnect monitoring loop, and what G-code cannot carry compared with STEP-NC and QIF.',
          },
        ],
      },
    ],
  },
  {
    id: 'engt305',
    name: 'ENGT 305: Advanced Technical Analysis',
    term: 'ODU',
    index: '/examples/engt305/index.html',
    modules: [
      {
        number: 1,
        title: 'MATLAB Fundamentals & Programming',
        examples: [
          {
            file: 'M01-WE11A-floodwall.html',
            name: 'Worked Example 1.1-A: Water Load on a Floodwall',
            description: 'Hydrostatic force and overturning moment in SI and US units in the Command Window, with an order-of-operations trap caught by units.',
          },
          {
            file: 'M01-WE12A-pipe-capacity-table.html',
            name: 'Worked Example 1.2-A: Storm Sewer Capacity Table',
            description: 'Manning full-flow capacity for a vector of pipe sizes with element-wise operators and an fprintf table.',
          },
          {
            file: 'M01-WE13A-manning-function.html',
            name: 'Worked Example 1.3-A: Turning the Capacity Calculation into a Function',
            description: 'Wraps the Manning calculation in a reusable, documented MATLAB function.',
          },
          {
            file: 'M01-WE14A-pipe-selection-loop.html',
            name: 'Worked Example 1.4-A: Selecting the Smallest Adequate Pipe',
            description: 'A while loop and an if check find the smallest standard pipe that carries the design flow at a self-cleansing velocity.',
          },
          {
            file: 'M01-WE15A-debugging.html',
            name: 'Worked Example 1.5-A: Debugging a Broken Capacity Script',
            description: 'Finds and fixes a run-time error, a silent wrong answer, and garbled output using messages, breakpoints, and a hand estimate.',
          },
        ],
      },
      {
        number: 2,
        title: 'Matrices, Functions & Plotting',
        examples: [
          {
            file: 'M02-WE21A-matrix-product.html',
            name: 'Worked Example 2.1-A: Checking a Matrix Product by Hand and in MATLAB',
            description: 'Multiplies two matrices with the row-by-column rule by hand, then confirms the product and checks that the operation does not commute.',
          },
          {
            file: 'M02-WE22A-solve-system.html',
            name: 'Worked Example 2.2-A: Solving a 3x3 Engineering System',
            description: 'Solves a 3x3 linear system with the backslash operator and verifies it against the determinant and the inverse.',
          },
          {
            file: 'M02-WE23A-stress-strain-import.html',
            name: 'Worked Example 2.3-A: Importing a Stress-Strain Test and Overlaying the Modulus',
            description: 'Imports a stress-strain test with readtable, plots the data, and overlays the fitted elastic modulus.',
          },
          {
            file: 'M02-WE24A-families-and-roots.html',
            name: 'Worked Example 2.4-A: Identifying the Family and Finding Roots',
            description: 'Identifies a data set\'s function family and locates its roots with roots and a sign check.',
          },
        ],
      },
      {
        number: 3,
        title: 'Differential Calculus',
        examples: [
          {
            file: 'M03-WE31A-sinusoid.html',
            name: 'Worked Example 3.1-A: Reading a Sinusoid\'s Parameters',
            description: 'Reads amplitude, angular and ordinary frequency, period, and phase from a sinusoid and plots it over two periods.',
          },
          {
            file: 'M03-WE32A-chain-rule.html',
            name: 'Worked Example 3.2-A: The Chain Rule on a Vibration',
            description: 'Differentiates a vibration signal by hand with the chain rule and verifies the result with symbolic diff.',
          },
          {
            file: 'M03-WE33A-optimization.html',
            name: 'Worked Example 3.3-A: The Angle That Maximizes Range',
            description: 'Finds the launch angle that maximizes projectile range by setting the derivative to zero, confirmed with fminbnd.',
          },
          {
            file: 'M03-WE34A-numeric-vs-symbolic.html',
            name: 'Worked Example 3.4-A: Numerical Derivative Versus the Exact Formula',
            description: 'Estimates a derivative with shrinking finite-difference steps and compares it to the exact symbolic value.',
          },
        ],
      },
      {
        number: 4,
        title: 'Integral Calculus',
        examples: [
          {
            file: 'M04-WE41A-antiderivative.html',
            name: 'Worked Example 4.1-A: From Antiderivative to Accumulated Area',
            description: 'Antidifferentiates a velocity to a displacement, then uses the definite integral for the distance travelled.',
          },
          {
            file: 'M04-WE42A-riemann-trapezoid.html',
            name: 'Worked Example 4.2-A: Riemann Sums and the Trapezoid Rule',
            description: 'Estimates an area with left and right Riemann sums and the trapezoid rule, then refines the grid toward the exact value.',
          },
          {
            file: 'M04-WE43A-integral-table.html',
            name: 'Worked Example 4.3-A: A Definite Integral from the Table',
            description: 'Evaluates a definite integral by hand from the x times e to the a x table entry, then confirms it numerically.',
          },
          {
            file: 'M04-WE44A-numeric-vs-symbolic.html',
            name: 'Worked Example 4.4-A: Numerical Area Versus the Exact Integral',
            description: 'Integrates exactly with int, approximates with trapz on refining grids, and builds velocity with cumtrapz.',
          },
        ],
      },
      {
        number: 5,
        title: 'Vector Analysis',
        examples: [
          {
            file: 'M05-WE51A-components.html',
            name: 'Worked Example 5.1-A: Magnitude and Direction of a Force',
            description: 'Writes a 3-D force in components, finds its magnitude and unit vector, and reads off the three direction angles with the cos-squared check.',
          },
          {
            file: 'M05-WE52A-dot-projection.html',
            name: 'Worked Example 5.2-A: Dot Product, Angle, Work, and Projection',
            description: 'Uses the dot product to find the angle between two vectors, the work done, and the scalar and vector projections.',
          },
          {
            file: 'M05-WE53A-cross-torque.html',
            name: 'Worked Example 5.3-A: Cross Product, Moment, and the Triple Scalar Product',
            description: 'Takes a moment as a cross product and a parallelepiped volume as a triple scalar product, verified against a determinant.',
          },
          {
            file: 'M05-WE54A-matlab-vectors.html',
            name: 'Worked Example 5.4-A: Vector Operations in MATLAB',
            description: 'Reproduces magnitude, dot, cross, angle, and projection with norm, dot, and cross, and verifies hand work with a tolerance.',
          },
        ],
      },
      {
        number: 6,
        title: 'Differential Equations',
        examples: [
          {
            file: 'M06-WE61A-classify.html',
            name: 'Worked Example 6.1-A: Classifying Four Equations',
            description: 'Classifies four differential equations by order, linearity, and type, and tells initial conditions from boundary conditions.',
          },
          {
            file: 'M06-WE62A-first-order.html',
            name: 'Worked Example 6.2-A: Heating an Oven',
            description: 'Solves a first-order linear ODE for oven temperature, reads the time constant and steady state, and plots the approach.',
          },
          {
            file: 'M06-WE63A-damping.html',
            name: 'Worked Example 6.3-A: Damping of a Suspension',
            description: 'Finds the damping ratio of a suspension from its characteristic equation and classifies the response as under-, critically, or overdamped.',
          },
          {
            file: 'M06-WE64A-ode45.html',
            name: 'Worked Example 6.4-A: Numerical and Exact Side by Side',
            description: 'Solves an ODE with ode45 and overlays the exact solution to check the numerical result.',
          },
          {
            file: 'M06-WE65A-simulink.html',
            name: 'Worked Example 6.5-A: Building a Second-Order Model',
            description: 'Builds a second-order system from integrator blocks in Simulink and compares the Scope output to the analytic response.',
          },
        ],
      },
      {
        number: 7,
        title: 'Probability & Statistics',
        examples: [
          {
            file: 'M07-WE71A-probability.html',
            name: 'Worked Example 7.1-A: Redundant Defect Sensors',
            description: 'Applies independence, the complement rule, and Bayes\' rule to a redundant pair of defect sensors.',
          },
          {
            file: 'M07-WE72A-distributions.html',
            name: 'Worked Example 7.2-A: Weld Inspection',
            description: 'Models weld defects with the binomial and Poisson distributions and reads a normal probability from z-scores.',
          },
          {
            file: 'M07-WE73A-statistics.html',
            name: 'Worked Example 7.3-A: Tensile Strength with Uncertainty',
            description: 'Computes the mean, standard deviation, standard error, and a confidence interval for a tensile-strength sample.',
          },
          {
            file: 'M07-WE74A-matlab-stats.html',
            name: 'Worked Example 7.4-A: From a Dataset to a Reported Result',
            description: 'Takes a raw dataset to a reported mean with uncertainty using mean, std, and a Monte Carlo check in MATLAB.',
          },
        ],
      },
      {
        number: 8,
        title: 'Curve Fitting & Regression',
        examples: [
          {
            file: 'M08-WE81A-linear-fit.html',
            name: 'Worked Example 8.1-A: Ohm\'s Law from Measurements',
            description: 'Fits a least-squares line to current and voltage data, reports the slope as resistance, and quantifies the fit with mean squared error and R-squared.',
          },
          {
            file: 'M08-WE82A-polynomial.html',
            name: 'Worked Example 8.2-A: Choosing a Polynomial Degree',
            description: 'Fits polynomials of increasing degree with polyfit and uses the fit statistics to choose a degree without overfitting.',
          },
          {
            file: 'M08-WE83A-correlation.html',
            name: 'Worked Example 8.3-A: Correlation of Process Variables',
            description: 'Computes the correlation coefficient for two process variables, interprets its sign and strength, and separates correlation from causation.',
          },
        ],
      },
    ],
  },
];

/** Flat list of all worked examples for a course (for sidebar). */
function getExamplesForCourse(courseId) {
  const course = EXAMPLE_COURSES.find((c) => c.id === courseId);
  if (!course) return [];
  return course.modules.flatMap((mod) =>
    mod.examples.map((example) => ({
      ...example,
      module: mod.number,
      moduleTitle: mod.title,
      link: `${course.index.replace('index.html', '')}${example.file}`,
    }))
  );
}

function getExampleCourse(courseId) {
  return EXAMPLE_COURSES.find((c) => c.id === courseId);
}
