/* HeatMind AI 3D 热处理场景动画逻辑
 *
 * 职责：渲染工业炉膛与金属工件，播放加热/保温/冷却动画，并同步绘制实时温度-时间曲线。
 * 说明：工件颜色、温度场与剖面均为简化教学示意，不代表真实三维温度场或实验实测数据。
 */
(function () {
  "use strict";

  function showFallback() {
    var fb = document.getElementById("cdn-fallback");
    if (fb) fb.classList.remove("hidden");
    var buttons = document.querySelectorAll("#controls button");
    for (var i = 0; i < buttons.length; i++) buttons[i].disabled = true;
  }

  if (typeof THREE === "undefined") {
    showFallback();
    return;
  }

  var HM = window.HM_PARAMS || {
    heating_temp: 850,
    holding_time: 60,
    cooling_method: "空冷",
    env_temp: 25,
    cooling_label: "",
    workpiece_shape: "cylinder",
    auto_start: false
  };

  var PHASE = { IDLE: "idle", HEATING: "heating", HOLDING: "holding", COOLING: "cooling", DONE: "done" };
  var COOLING_SECONDS = { "炉冷": 16, "空冷": 9, "油冷": 5.5, "水冷": 3 };
  var HEATING_SECONDS = 4.0;

  var state = { phase: PHASE.IDLE, running: false, t: 0, temp: HM.env_temp, progress: 0 };

  var stageEl = document.getElementById("stage");
  var scene, camera, renderer, controls;
  var workpiece, workpieceMat, coreMat, glowLight;
  var furnaceElementsMat, furnaceLight;
  var mediumDisc, mediumMat;
  var clipPlane, sectionMode = false;
  var coreTemp = HM.env_temp;
  var steam = null;
  var steamVelocities = [];
  var rafId = null;
  var clock;

  var chartCanvas = document.getElementById("mini-chart");
  var chartCtx = chartCanvas ? chartCanvas.getContext("2d") : null;
  var chartHistory = [];
  var chartTime = 0;

  var colorStops = [
    { t: 25, c: new THREE.Color(0x3a414a) },
    { t: 300, c: new THREE.Color(0x57120b) },
    { t: 600, c: new THREE.Color(0x8a1f0f) },
    { t: 800, c: new THREE.Color(0xd84a12) },
    { t: 1000, c: new THREE.Color(0xffa030) }
  ];

  function tempToColor(t) {
    for (var i = 0; i < colorStops.length - 1; i++) {
      var a = colorStops[i];
      var b = colorStops[i + 1];
      if (t <= b.t) {
        var k = (t - a.t) / (b.t - a.t);
        return a.c.clone().lerp(b.c, k);
      }
    }
    return colorStops[colorStops.length - 1].c.clone();
  }

  function holdingSeconds() {
    return 2.0 + (HM.holding_time / 180.0) * 4.0;
  }

  function coolingSeconds() {
    return COOLING_SECONDS[HM.cooling_method] || 9;
  }

  function easeInOut(t) {
    return t * t * (3 - 2 * t);
  }

  function steamCount() {
    return { "水冷": 200, "油冷": 110, "空冷": 40, "炉冷": 0 }[HM.cooling_method] || 0;
  }

  function initSteam() {
    var count = 240;
    var positions = new Float32Array(count * 3);
    var colors = new Float32Array(count * 3);
    steamVelocities = [];
    for (var i = 0; i < count; i++) {
      positions[i * 3 + 1] = -100;
      colors[i * 3] = 1;
      colors[i * 3 + 1] = 1;
      colors[i * 3 + 2] = 1;
      steamVelocities.push({ vx: 0, vy: 0, vz: 0 });
    }
    var geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    var mat = new THREE.PointsMaterial({
      size: 0.08,
      vertexColors: true,
      transparent: true,
      opacity: 0,
      depthWrite: false
    });
    steam = new THREE.Points(geo, mat);
    scene.add(steam);
  }

  function emitSteam() {
    var n = steamCount();
    var pos = steam.geometry.attributes.position.array;
    var col = steam.geometry.attributes.color.array;
    var isOil = HM.cooling_method === "油冷";
    for (var i = 0; i < pos.length / 3; i++) {
      if (i < n) {
        var ang = Math.random() * Math.PI * 2;
        var r = 1.05 + Math.random() * 0.15;
        pos[i * 3] = Math.cos(ang) * r;
        pos[i * 3 + 1] = Math.random() * 2.3 - 0.1;
        pos[i * 3 + 2] = Math.sin(ang) * r;
        steamVelocities[i] = {
          vx: (Math.random() - 0.5) * 0.15,
          vy: 0.25 + Math.random() * 0.5,
          vz: (Math.random() - 0.5) * 0.15
        };
        var g = 0.75 + Math.random() * 0.25;
        col[i * 3] = g;
        col[i * 3 + 1] = g * (isOil ? 0.72 : 1.0);
        col[i * 3 + 2] = g * (isOil ? 0.32 : 1.0);
      } else {
        pos[i * 3 + 1] = -100;
      }
    }
    steam.geometry.attributes.position.needsUpdate = true;
    steam.geometry.attributes.color.needsUpdate = true;
    steam.material.opacity = n > 0 ? 0.55 : 0;
  }

  function updateSteam(dt) {
    var n = steamCount();
    if (n === 0) return;
    var pos = steam.geometry.attributes.position.array;
    for (var i = 0; i < n; i++) {
      var v = steamVelocities[i];
      if (pos[i * 3 + 1] > 4.0) pos[i * 3 + 1] = -0.1;
      pos[i * 3] += v.vx * dt;
      pos[i * 3 + 1] += v.vy * dt;
      pos[i * 3 + 2] += v.vz * dt;
    }
    steam.geometry.attributes.position.needsUpdate = true;
  }

  function hideSteam() {
    var pos = steam.geometry.attributes.position.array;
    for (var i = 0; i < pos.length / 3; i++) pos[i * 3 + 1] = -100;
    steam.geometry.attributes.position.needsUpdate = true;
    steam.material.opacity = 0;
  }

  function updateEnvironment() {
    var heating = state.phase === PHASE.HEATING || state.phase === PHASE.HOLDING;
    furnaceElementsMat.emissiveIntensity = heating ? 1.2 : 0.0;
    furnaceLight.intensity = heating ? 2.2 : 0.0;
    var opacity = 0;
    var color = 0x3b9bff;
    if (state.phase === PHASE.COOLING) {
      if (HM.cooling_method === "水冷") { opacity = 0.32; color = 0x3b9bff; }
      else if (HM.cooling_method === "油冷") { opacity = 0.28; color = 0xffb347; }
      else if (HM.cooling_method === "空冷") { opacity = 0.08; color = 0x9fb6c8; }
    }
    mediumMat.opacity = opacity;
    mediumMat.color.setHex(color);
  }

  function applyTemperature() {
    var color = tempToColor(state.temp);
    workpieceMat.color.copy(color);
    var glow = Math.max(0, (state.temp - 300) / 700);
    workpieceMat.emissive.copy(color);
    workpieceMat.emissiveIntensity = glow * 0.9;
    glowLight.intensity = glow * 3.2;
    glowLight.color.copy(color);
  }

  function updateCore(dt) {
    var rate = state.phase === PHASE.COOLING ? 0.7 : 2.5;
    coreTemp += (state.temp - coreTemp) * Math.min(1, dt * rate);
    if (coreMat) {
      var c = tempToColor(coreTemp);
      coreMat.color.copy(c);
      coreMat.emissive.copy(c);
      coreMat.emissiveIntensity = Math.max(0, (coreTemp - 300) / 700) * 0.7;
    }
  }

  function setPhase(p) {
    state.phase = p;
    state.t = 0;
  }

  function resetChart() {
    chartHistory = [];
    chartTime = 0;
    drawChart();
  }

  function drawChart() {
    if (!chartCtx) return;
    var w = chartCanvas.width;
    var h = chartCanvas.height;
    chartCtx.clearRect(0, 0, w, h);
    chartCtx.strokeStyle = "#1d2936";
    chartCtx.lineWidth = 1;
    for (var i = 0; i <= 4; i++) {
      var gy = 12 + ((h - 24) / 4) * i;
      chartCtx.beginPath();
      chartCtx.moveTo(28, gy);
      chartCtx.lineTo(w - 6, gy);
      chartCtx.stroke();
    }
    chartCtx.fillStyle = "#5b6b7d";
    chartCtx.font = "10px sans-serif";
    chartCtx.fillText("T/℃", 2, 10);
    chartCtx.fillText("t/s", w - 24, h - 2);

    var maxT = Math.max(1, chartTime);
    if (chartHistory.length > 1) {
      chartCtx.strokeStyle = "#ff8a2a";
      chartCtx.lineWidth = 2;
      chartCtx.beginPath();
      for (var j = 0; j < chartHistory.length; j++) {
        var px = 28 + (chartHistory[j].t / maxT) * (w - 36);
        var py = h - 10 - (chartHistory[j].T / 1000) * (h - 26);
        if (j === 0) chartCtx.moveTo(px, py);
        else chartCtx.lineTo(px, py);
      }
      chartCtx.stroke();
    }
  }

  function start() {
    resetChart();
    coreTemp = HM.env_temp;
    setPhase(PHASE.HEATING);
    state.running = true;
    state.progress = 0;
    state.temp = HM.env_temp;
    hideSteam();
    updateEnvironment();
  }

  function pause() {
    state.running = false;
  }

  function resume() {
    if (state.phase !== PHASE.IDLE && state.phase !== PHASE.DONE) state.running = true;
  }

  function reset() {
    state.running = false;
    state.phase = PHASE.IDLE;
    state.t = 0;
    state.temp = HM.env_temp;
    state.progress = 0;
    coreTemp = HM.env_temp;
    hideSteam();
    applyTemperature();
    updateEnvironment();
    updateHud();
    resetChart();
  }

  function advance(dt) {
    if (!state.running) return;

    if (state.phase === PHASE.HEATING) {
      state.t += dt / HEATING_SECONDS;
      var ht = Math.min(1, state.t);
      state.temp = HM.env_temp + (HM.heating_temp - HM.env_temp) * easeInOut(ht);
      state.progress = 0.35 * ht;
      if (state.t >= 1) setPhase(PHASE.HOLDING);
    } else if (state.phase === PHASE.HOLDING) {
      state.t += dt / holdingSeconds();
      var hn = Math.min(1, state.t);
      state.temp = HM.heating_temp;
      state.progress = 0.35 + 0.25 * hn;
      if (state.t >= 1) {
        setPhase(PHASE.COOLING);
        emitSteam();
      }
    } else if (state.phase === PHASE.COOLING) {
      state.t += dt / coolingSeconds();
      var ck = Math.min(1, state.t);
      state.temp = HM.env_temp + (HM.heating_temp - HM.env_temp) * Math.exp(-4.5 * ck);
      state.progress = 0.6 + 0.4 * ck;
      updateSteam(dt);
      if (state.t >= 1) {
        state.phase = PHASE.DONE;
        state.running = false;
        hideSteam();
      }
    }
    updateCore(dt);
    applyTemperature();
    updateEnvironment();
    updateHud();
  }

  function phaseLabel() {
    var labels = {};
    labels[PHASE.IDLE] = "待机";
    labels[PHASE.HEATING] = "加热阶段";
    labels[PHASE.HOLDING] = "保温阶段";
    labels[PHASE.COOLING] = "冷却阶段";
    labels[PHASE.DONE] = "完成";
    return labels[state.phase] || "待机";
  }

  function updateHud() {
    document.getElementById("phase").textContent = phaseLabel();
    document.getElementById("temp").textContent = Math.round(state.temp) + " ℃";
    document.getElementById("progress").textContent = Math.round(state.progress * 100) + "%";
    document.getElementById("cooling").textContent = HM.cooling_label || HM.cooling_method;
    document.getElementById("legend-temp").textContent = "当前 " + Math.round(state.temp) + " ℃";
  }

  function bindControls() {
    document.getElementById("btn-start").addEventListener("click", start);
    document.getElementById("btn-pause").addEventListener("click", pause);
    document.getElementById("btn-resume").addEventListener("click", resume);
    document.getElementById("btn-reset").addEventListener("click", reset);
    document.getElementById("btn-section").addEventListener("click", toggleSection);
    document.getElementById("btn-view").addEventListener("click", resetView);
  }

  function toggleSection() {
    sectionMode = !sectionMode;
    var planes = sectionMode ? [clipPlane] : [];
    workpieceMat.clippingPlanes = planes;
    workpieceMat.needsUpdate = true;
    if (coreMat) {
      coreMat.clippingPlanes = planes;
      coreMat.needsUpdate = true;
    }
    document.getElementById("btn-section").textContent = sectionMode ? "整体" : "剖面";
  }

  function resetView() {
    camera.position.set(3.4, 2.2, 5.2);
    controls.target.set(0, 0, 0);
    controls.update();
  }

  function onResize() {
    if (!stageEl) return;
    var w = stageEl.clientWidth;
    var h = stageEl.clientHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  }

  function animate() {
    rafId = requestAnimationFrame(animate);
    var dt = Math.min(clock.getDelta(), 0.1);
    controls.update();
    advance(dt);
    if (state.running) {
      chartTime += dt;
      chartHistory.push({ t: chartTime, T: state.temp });
      drawChart();
    }
    renderer.render(scene, camera);
  }

  function buildGear() {
    var teeth = 14;
    var outer = 1.0;
    var inner = 0.72;
    var shape = new THREE.Shape();
    for (var i = 0; i < teeth * 2; i++) {
      var ang = (i / (teeth * 2)) * Math.PI * 2;
      var rad = (i % 2 === 0) ? outer : inner;
      var x = Math.cos(ang) * rad;
      var y = Math.sin(ang) * rad;
      if (i === 0) shape.moveTo(x, y);
      else shape.lineTo(x, y);
    }
    shape.closePath();
    var hole = new THREE.Path();
    hole.absarc(0, 0, 0.26, 0, Math.PI * 2, true);
    shape.holes.push(hole);
    var geo = new THREE.ExtrudeGeometry(shape, {
      depth: 0.42,
      bevelEnabled: true,
      bevelThickness: 0.04,
      bevelSize: 0.04,
      bevelSegments: 2
    });
    var group = new THREE.Group();
    group.add(new THREE.Mesh(geo, workpieceMat));
    return group;
  }

  function buildShaft() {
    var group = new THREE.Group();
    var segs = [
      { r: 0.72, h: 0.9, y: -0.75 },
      { r: 1.0, h: 0.8, y: 0.1 },
      { r: 0.52, h: 0.8, y: 0.9 }
    ];
    for (var i = 0; i < segs.length; i++) {
      var s = segs[i];
      var cyl = new THREE.Mesh(new THREE.CylinderGeometry(s.r, s.r, s.h, 48, 1), workpieceMat);
      cyl.position.y = s.y;
      group.add(cyl);
    }
    return group;
  }

  function buildPlate() {
    var group = new THREE.Group();
    group.add(new THREE.Mesh(new THREE.BoxGeometry(2.5, 0.35, 1.6), workpieceMat));
    return group;
  }

  function buildWorkpiece() {
    var shape = HM.workpiece_shape || "cylinder";
    var group = new THREE.Group();
    if (shape === "gear") {
      group.add(buildGear());
    } else if (shape === "shaft") {
      group.add(buildShaft());
    } else if (shape === "plate") {
      group.add(buildPlate());
    } else {
      group.add(new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 2.4, 64, 1), workpieceMat));
      if (coreMat) {
        group.add(new THREE.Mesh(new THREE.CylinderGeometry(0.82, 0.82, 2.3, 64, 1), coreMat));
      }
    }
    group.traverse(function (obj) {
      if (obj.isMesh) {
        obj.castShadow = true;
        obj.receiveShadow = true;
      }
    });
    return group;
  }

  function buildFurnace() {
    var group = new THREE.Group();
    var shellMat = new THREE.MeshStandardMaterial({ color: 0x1a222e, metalness: 0.7, roughness: 0.5 });
    var liningMat = new THREE.MeshStandardMaterial({ color: 0x4a3020, metalness: 0.1, roughness: 0.9 });
    function panel(w, h, d, x, y, z, mat) {
      var m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
      m.position.set(x, y, z);
      m.receiveShadow = true;
      group.add(m);
      return m;
    }
    panel(4.4, 3.2, 0.16, 0, 0.2, -2.3, shellMat);
    panel(0.16, 3.2, 4.4, -2.3, 0.2, 0, shellMat);
    panel(0.16, 3.2, 4.4, 2.3, 0.2, 0, shellMat);
    panel(4.4, 0.16, 4.4, 0, 1.85, 0, shellMat);
    panel(3.8, 2.8, 0.08, 0, 0.2, -2.1, liningMat);

    furnaceElementsMat = new THREE.MeshStandardMaterial({
      color: 0x1a1a1a,
      emissive: 0xff6a1a,
      emissiveIntensity: 0,
      metalness: 0.5,
      roughness: 0.4
    });
    for (var i = -1; i <= 1; i++) {
      var rod = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 2.6, 12, 1), furnaceElementsMat);
      rod.rotation.z = Math.PI / 2;
      rod.position.set(0, 0.2 + i * 0.55, -2.05);
      group.add(rod);
    }
    return group;
  }

  function buildEnvironment() {
    try {
      var pmrem = new THREE.PMREMGenerator(renderer);
      var envScene = new THREE.Scene();
      var box = new THREE.Mesh(
        new THREE.BoxGeometry(20, 20, 20),
        new THREE.MeshBasicMaterial({ color: 0x0a0f16, side: THREE.BackSide })
      );
      envScene.add(box);
      function addPanel(x, y, z, color) {
        var m = new THREE.Mesh(new THREE.PlaneGeometry(7, 7), new THREE.MeshBasicMaterial({ color: color }));
        m.position.set(x, y, z);
        m.lookAt(0, 0, 0);
        envScene.add(m);
      }
      addPanel(0, 8, 0, 0x1d2b3a);
      addPanel(-8, 2, 4, 0xff7a1a);
      addPanel(8, -2, 4, 0x1f5f8f);
      addPanel(4, -5, -5, 0x2a3a4a);
      scene.environment = pmrem.fromScene(envScene, 0.04).texture;
      pmrem.dispose();
    } catch (e) {
      scene.environment = null;
    }
  }

  function init() {
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x080d14);
    scene.fog = new THREE.Fog(0x080d14, 10, 42);

    camera = new THREE.PerspectiveCamera(45, stageEl.clientWidth / stageEl.clientHeight, 0.1, 100);
    camera.position.set(3.4, 2.2, 5.2);

    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(stageEl.clientWidth, stageEl.clientHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.localClippingEnabled = true;
    stageEl.appendChild(renderer.domElement);

    buildEnvironment();

    controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.target.set(0, 0, 0);
    controls.minDistance = 2.6;
    controls.maxDistance = 12;
    controls.maxPolarAngle = Math.PI * 0.62;

    scene.add(new THREE.AmbientLight(0x607080, 0.9));
    var key = new THREE.DirectionalLight(0xffffff, 1.3);
    key.position.set(5, 7, 4);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    scene.add(key);

    glowLight = new THREE.PointLight(0xff5a1a, 0, 8, 2);
    glowLight.position.set(0, 1.6, 0);
    scene.add(glowLight);

    furnaceLight = new THREE.PointLight(0xff6a1a, 0, 6, 2);
    furnaceLight.position.set(0, 0.4, -1.2);
    scene.add(furnaceLight);

    var ground = new THREE.Mesh(
      new THREE.CircleGeometry(7, 64),
      new THREE.MeshStandardMaterial({ color: 0x111922, roughness: 0.85, metalness: 0.5 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -1.2;
    ground.receiveShadow = true;
    scene.add(ground);

    var grid = new THREE.GridHelper(12, 24, 0x2c3a4c, 0x182230);
    grid.position.y = -1.19;
    scene.add(grid);

    workpieceMat = new THREE.MeshStandardMaterial({
      color: 0x4a5662,
      metalness: 0.95,
      roughness: 0.28,
      emissive: 0x000000,
      emissiveIntensity: 0,
      envMapIntensity: 0.7
    });
    coreMat = new THREE.MeshStandardMaterial({
      color: 0x2c333b,
      metalness: 0.75,
      roughness: 0.45,
      emissive: 0x000000,
      emissiveIntensity: 0,
      envMapIntensity: 0.4
    });
    clipPlane = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0);

    workpiece = buildWorkpiece();
    scene.add(workpiece);

    var base = new THREE.Mesh(
      new THREE.CylinderGeometry(1.7, 1.9, 0.18, 64, 1),
      new THREE.MeshStandardMaterial({ color: 0x0d141c, metalness: 0.6, roughness: 0.5 })
    );
    base.position.y = -1.28;
    base.receiveShadow = true;
    scene.add(base);

    scene.add(buildFurnace());

    mediumMat = new THREE.MeshBasicMaterial({
      color: 0x3b9bff,
      transparent: true,
      opacity: 0,
      depthWrite: false
    });
    mediumDisc = new THREE.Mesh(new THREE.CircleGeometry(2.3, 48), mediumMat);
    mediumDisc.rotation.x = -Math.PI / 2;
    mediumDisc.position.y = -1.19;
    scene.add(mediumDisc);

    initSteam();
    bindControls();
    window.addEventListener("resize", onResize);
    window.addEventListener("beforeunload", function () {
      if (rafId) cancelAnimationFrame(rafId);
    });

    clock = new THREE.Clock();
    applyTemperature();
    updateEnvironment();
    updateHud();
    drawChart();
    if (HM.auto_start) start();
    animate();
  }

  init();
})();
