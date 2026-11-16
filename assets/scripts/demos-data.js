// demos-data.js — single source of truth for educational demo indexes and sidebars.
// Copy this file to k3smith.github.io/assets/scripts/demos-data.js

const DEMO_COURSES = [
  {
    id: 'met320',
    name: 'MET 320 — Machine Elements',
    term: 'ODU',
    index: '/demos/met320/index.html',
    modules: [
      {
        number: 1,
        title: 'Design Process & Materials',
        demos: [
          {
            file: 'M01-01-GearReducerDemo.html',
            name: 'Gear Reducer Drive System',
            description: 'Explore speed ratios, torque, and power through a multi-stage gear reducer.',
          },
          {
            file: 'M01-02-TensileTestLab.html',
            name: 'Virtual Tensile Test Lab',
            description: 'Stress–strain curves, yield, ultimate strength, and ductile vs. brittle behavior.',
          },
          {
            file: 'M01-03-SteelDecoderGame.html',
            name: 'Steel Decoder Challenge',
            description: 'Practice decoding AISI steel designations and heat-treatment suffixes.',
          },
        ],
      },
      {
        number: 2,
        title: 'Stress Analysis',
        demos: [
          {
            file: 'M02-08-MohrsCircleDemo.html',
            name: "Mohr's Circle",
            description: 'Interactive plane-stress element and Mohr\'s circle for principal stresses.',
          },
        ],
      },
      {
        number: 3,
        title: 'Fatigue & Flexible Drives',
        demos: [
          {
            file: 'M03-FE-Find-the-Errors-Fatigue-Solution.html',
            name: 'Find the Errors: Fatigue Solution',
            description: 'Find the errors in a fatigue calculation and solution.',
          },
            {
              file: 'M03-03-GoodmanDiagramDemo.html',
              name: 'Goodman Diagram',
              description: 'Plot mean and alternating stress; check modified Goodman safety factor.',
            },
          {
            file: 'M03-05-BeltDriveDemo.html',
            name: 'V-Belt Drive Kinematics',
            description: 'Center distance, pulley diameters, belt speed, and arc of contact.',
          },
        ],
      },
      {
        number: 4,
        title: 'Gears',
        demos: [
          {
            file: 'M04-01-GearMeshDemo.html',
            name: 'Gear Mesh & Involute Action',
            description: 'Module, pitch diameter, center distance, and involute tooth contact.',
          },
          {
            file: 'M04-DS-Design-Challenge-Gear-Reducer.html',
            name: 'Design Challenge: Compact Gear Reducer',
            description: 'Hit the velocity ratio, avoid interference, hold the contact ratio and the simplified AGMA bending stress in bounds, and minimize center distance.',
          },
        ],
      },
      {
        number: 6,
        title: 'Shafts & Bearings',
        demos: [
          {
            file: 'M06-02-ShaftDesignDemo.html',
            name: 'Shaft Loading & Design',
            description: 'Combined bending and torsion; von Mises stress and diameter iteration.',
          },
        ],
      },
      {
        number: 7,
        title: 'Fits & Fasteners',
        demos: [
          {
            file: 'M07-02-FitsVisualizerDemo.html',
            name: 'Fits & Tolerance Zones',
            description: 'Visualize hole/shaft tolerance zones and ISO fit designations.',
          },
        ],
      },
      {
        number: 8,
        title: 'Springs',
        demos: [
          {
            file: 'M08-03-SpringDesignerDemo.html',
            name: 'Compression Spring Designer',
            description: 'Wire diameter, mean coil diameter, active coils, and spring rate.',
          },
        ],
      },
    ],
  },
  {
    id: 'engt305',
    name: 'ENGT 305: Advanced Technical Analysis',
    term: 'ODU',
    index: '/demos/engt305/index.html',
    // Planned demos are added here as each file is built, so no card points at a missing file.
    modules: [
      {
        number: 2,
        title: 'Matrices, Functions & Plotting',
        demos: [
          {
            file: 'M02-01-MatrixMultiplyDemo.html',
            name: 'Matrix Multiplication Visualizer',
            description: 'Build A x B one entry at a time; see the dimension rule and why order matters.',
          },
          {
            file: 'M02-02-LinearSystemSolverDemo.html',
            name: 'Solving A x = b',
            description: 'Two equations drawn as two lines; change the coefficients and see when a solution exists and what the determinant says.',
          },
          {
            file: 'M02-03-FunctionFamiliesDemo.html',
            name: 'Function Families Explorer',
            description: 'Linear, power, exponential, logarithmic and more: see what each parameter controls, then test yourself.',
          },
        ],
      },
      {
        number: 3,
        title: 'Differential Calculus',
        demos: [
          {
            file: 'M03-01-TangentLineDemo.html',
            name: 'Tangent Line and the Derivative',
            description: 'Slide a second point toward the first and watch the secant slope settle on the derivative.',
          },
          {
            file: 'M03-02-SinusoidDemo.html',
            name: 'Sinusoid Explorer',
            description: 'Set amplitude, frequency, and phase; see the wave and its rate of change.',
          },
          {
            file: 'M03-03-FiniteDifferenceDemo.html',
            name: 'Finite Difference vs Exact',
            description: 'Shrink the step size and see the derivative estimate improve, then fall apart from round-off.',
          },
        ],
      },
      {
        number: 4,
        title: 'Integral Calculus',
        demos: [
          {
            file: 'M04-01-RiemannSumDemo.html',
            name: 'Riemann Sum and Trapezoid Area',
            description: 'Add strips and watch the area approximation converge; left, right, mid, trapezoid.',
          },
          {
            file: 'M04-02-AccumulationDemo.html',
            name: 'Running Integral',
            description: 'Sweep across time and watch the area under a rate curve build into a total.',
          },
        ],
      },
      {
        number: 5,
        title: 'Vector Analysis',
        demos: [
          {
            file: 'M05-01-DotCrossProductDemo.html',
            name: 'Dot and Cross Product',
            description: 'Drag two vectors; see the dot product, projection, and the cross product area.',
          },
          {
            file: 'M05-02-VectorComponentsDemo.html',
            name: '3D Vector Components',
            description: 'Set three components; see the magnitude, the unit vector, and the direction angles.',
          },
          {
            file: 'M05-03-TorqueWorkDemo.html',
            name: 'Torque and Work',
            description: 'One force, two jobs: the cross product measures turning and the dot product measures moving.',
          },
        ],
      },
      {
        number: 6,
        title: 'Differential Equations & System Response',
        demos: [
          {
            file: 'M06-02-FirstOrderResponseDemo.html',
            name: 'First-Order Response',
            description: 'Set the time constant and the forcing; see the natural part fade and the forced part stay.',
          },
          {
            file: 'M06-01-DampingDemo.html',
            name: 'Second-Order Damping Explorer',
            description: 'Vary the damping ratio and natural frequency; see under, critical, and overdamped response and the roots of the characteristic equation.',
          },
          {
            file: 'M06-03-IntegratorLoopDemo.html',
            name: 'Integrator Loop Builder',
            description: 'A block diagram is a differential equation drawn as a picture: set gains and initial conditions, follow the signal around the loop, and read the Scope.',
          },
        ],
      },
      {
        number: 7,
        title: 'Probability & Statistics',
        demos: [
          {
            file: 'M07-05-DistributionExplorerDemo.html',
            name: 'Distribution Explorer',
            description: 'Binomial, Poisson, normal, and exponential: set the parameters, shade a probability, and watch the binomial approach the normal.',
          },
          {
            file: 'M07-01-NormalToleranceDemo.html',
            name: 'Normal Distribution and Tolerance',
            description: 'Set the process mean and standard deviation; see the fraction of parts inside the tolerance.',
          },
          {
            file: 'M07-02-SamplingDemo.html',
            name: 'Sampling and Estimation',
            description: 'Draw samples again and again; see how far a sample mean lands from the truth and how sample size changes that.',
          },
          {
            file: 'M07-03-ReturnPeriodDemo.html',
            name: 'Return Period and Flood Risk',
            description: 'Estimate the yearly chance of a design storm from a record, then see how it adds up over a service life.',
          },
          {
            file: 'M07-04-ProbabilitySimDemo.html',
            name: 'Experimental vs Theoretical Probability',
            description: 'Count outcomes or run the experiment many times, and watch the two answers come together.',
          },
        ],
      },
      {
        number: 8,
        title: 'Curve Fitting',
        demos: [
          {
            file: 'M08-01-RegressionDemo.html',
            name: 'Least Squares and Overfitting',
            description: 'Fit a line to draggable data, see residuals and R-squared, then overfit with degree.',
          },
          {
            file: 'M08-02-LogLogFitDemo.html',
            name: 'Log-Log Power-Law Fit',
            description: 'Plot power-law data on log-log axes, where it becomes a straight line you can fit.',
          },
          {
            file: 'M08-03-CorrelationDemo.html',
            name: 'Correlation and Covariance',
            description: 'See what each point contributes, why covariance depends on units, and where both can mislead.',
          },
        ],
      },
    ],
  },
  {
    id: 'met475',
    name: 'MET 475 — Marine Engineering I',
    term: 'ODU',
    index: '/demos/met475/index.html',
    modules: [
      {
        number: 1,
        title: 'Marine Engineering & the Ship as a System',
        demos: [
          {
            file: 'M01-01-SystemsExplorerDemo.html',
            name: 'Engine Room Systems Explorer',
            description: 'Click each shipboard system to see what it supplies to the main engine and what happens if it fails.',
          },
          {
            file: 'M01-02-EngineRoomCutawayDemo.html',
            name: 'Engine Room Cutaway',
            description: 'Explore a labeled side-elevation cutaway of a ship engine room: main engine, control room, platforms, tanks, shaft, and propeller.',
          },
          {
            file: 'M01-03-FuelOilFlowDemo.html',
            name: 'Fuel Oil Flow: Bunker to Engine',
            description: 'Step through fuel oil treatment from the bunker tank to the engine: transfer, settling, purifying, service tank, boosting, and heating.',
          },
        ]
      },
      {
        number: 2,
        title: 'Marine Steam Generation, Boilers & Combustion',
        demos: [
          {
            file: 'M02-01-BoilerExplorer.html',
            name: 'Water-Tube Boiler Explorer',
            description: 'Click each part of a two-drum water-tube boiler: drums, downcomers, risers, furnace, burner, superheater, and economizer.',
          },
          {
            file: 'M02-02-CombustionAirCalculator.html',
            name: 'Combustion Air Calculator',
            description: 'Set fuel composition and excess air to compute stoichiometric air, the air-fuel ratio, and the flue-gas make-up.',
          },
          {
            file: 'M02-03-BoilerPerformanceCalculator.html',
            name: 'Boiler Performance Calculator',
            description: 'Vary fuel rate, calorific value, steam rate, and enthalpies to see boiler efficiency and equivalent evaporation.',
          },
        ]
      }
    ]
  },
  {
    id: 'mfet410',
    name: 'MFET 410: Computer Numerical Control in Production',
    term: 'ODU',
    index: '/demos/mfet410/index.html',
    modules: [
      {
        number: 2,
        title: 'Material Removal Physics',
        demos: [
          {
            file: 'M02-03-SpindleFeasibilityDemo.html',
            name: 'Spindle Curve Feasibility',
            description: 'Place a turning or side-milling cut on the spindle torque and power curves and see which limit it reaches first.',
          },
        ]
      },
      {
        number: 3,
        title: 'Machining Economics and Optimization',
        demos: [
          {
            file: 'M03-03-MachiningEconomicsDemo.html',
            name: 'Machining Economics Explorer',
            description: 'Plot cost per part and cycle time against cutting speed, find both optima, and see when a machine limit sets the best feasible speed.',
          },
        ]
      }
    ]
  }
];

/** Flat list of all demos for a course (for sidebar). */
function getDemosForCourse(courseId) {
  const course = DEMO_COURSES.find((c) => c.id === courseId);
  if (!course) return [];
  return course.modules.flatMap((mod) =>
    mod.demos.map((demo) => ({
      ...demo,
      module: mod.number,
      moduleTitle: mod.title,
      link: `${course.index.replace('index.html', '')}${demo.file}`,
    }))
  );
}

function getCourse(courseId) {
  return DEMO_COURSES.find((c) => c.id === courseId);
}
