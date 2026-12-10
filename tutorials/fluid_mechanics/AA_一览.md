# 工程流体力学——一览（附录字典）

> 本文件是附录：概念与公式的字典。它给的是"定义 + 首次出现 + 理解层次"，不替代正文推导。
> 理解层次三档：**要会用**（能算、能判断）、**要认识**（知道存在、知道何时找它）、**知道即可**（本课不展开）。
> 编号规则：概念条目与公式条目各自连续编号（`C-01`、`F-01`），随写作推进增量维护，不重排。

## 概念

| 编号 | 概念 | 英文/缩写 | 定义（是什么） | 首次出现 | 理解层次 |
|---|---|---|---|---|---|
| C-01 | 连续介质假设 | continuum hypothesis | 忽略分子结构，把流体看成密度、速度、压强连续分布的物质，使这些量可微可积 | 01 | 要会用（含失效判据） |
| C-02 | 流体质点 | fluid particle | 宏观上"足够小、微观上足够大"的流体微元，有质量但不是分子，也不是几何点 | 01 | 要会用 |
| C-03 | Knudsen 数 | Kn | $Kn=\lambda/L$，分子平均自由程与流动特征尺度之比，判断连续介质是否成立 | 01 | 要会用 |
| C-04 | 密度 | density，$\rho$ | 单位体积的质量，$\mathrm{kg/m^3}$ | 01 | 要会用 |
| C-05 | 重度 | specific weight，$\gamma$ | 单位体积的重量，$\gamma=\rho g$，$\mathrm{N/m^3}$ | 01 | 要会用 |
| C-06 | 相对密度 | relative density，$d$ | 流体密度与 $4^\circ\mathrm C$ 水密度之比，无量纲 | 01 | 要认识 |
| C-07 | 比容 | specific volume，$v$ | 单位质量的体积，$v=1/\rho$，$\mathrm{m^3/kg}$ | 01 | 要认识 |
| C-08 | 无滑移条件 | no-slip condition | 紧贴固体壁面的流体与壁面没有相对速度 | 01 | 要会用 |
| C-09 | 动力粘度 | dynamic viscosity，$\mu$ | 切应力与速度梯度的比例系数，$\mathrm{Pa\cdot s}$ | 01 | 要会用 |
| C-10 | 运动粘度 | kinematic viscosity，$\nu$ | $\nu=\mu/\rho$，动量扩散的度量，$\mathrm{m^2/s}$ | 01 | 要会用 |
| C-11 | 速度梯度（剪切率） | velocity gradient / shear rate，$\mathrm du/\mathrm dy$ | 相邻流层速度差与层间距离之比，$\mathrm{s^{-1}}$ | 01 | 要会用 |
| C-12 | 牛顿流体 | Newtonian fluid | 切应力与剪切率成正比、$\mu$ 不随剪切率变的流体 | 01 | 要会用 |
| C-13 | 非牛顿流体 | non-Newtonian fluid | 表观粘度随剪切率或时间变化的流体（剪稀、剪稠、宾汉塑性、触变） | 01 | 要认识 |
| C-14 | 理想流体 | ideal / inviscid fluid | 令 $\mu=0$ 的模型流体；不存在的近似，但大 $Re$ 下主体流动适用 | 01 | 要会用（含边界） |
| C-15 | 体积模量 | bulk modulus，$K$ | $K=-\mathrm dp/(\mathrm dV/V)$，压缩性的倒数，$\mathrm{Pa}$ | 01 | 要会用 |
| C-16 | 声速 | speed of sound，$c$ | 小扰动在流体中传播的速度，$c=\sqrt{\mathrm dp/\mathrm d\rho}$；理想气体 $c=\sqrt{\gamma RT}$ | 01 | 要会用 |
| C-17 | 马赫数 | Mach number，$Ma$ | 流速与当地声速之比，判断流动是否需要按可压缩处理 | 01 | 要会用 |
| C-18 | 表面张力系数 | surface tension，$\sigma$ | 液体表面单位长度上的拉力（等价于单位面积表面能），$\mathrm{N/m}$ | 01 | 要会用 |
| C-19 | 接触角 | contact angle，$\theta$ | 液面与固体壁面的夹角，决定润湿（$\theta<90^\circ$）与不润湿 | 01 | 要认识 |
| C-20 | 拉普拉斯附加压强 | Laplace pressure | 弯曲液面两侧的压强差，球面 $2\sigma/R$、柱面 $\sigma/R$ | 01 | 要会用 |
| C-21 | 质量力 | body force | 作用在每个流体质点上、与质量成正比的力（重力、惯性力） | 01 | 要会用 |
| C-22 | 表面力 | surface force | 作用在流体团表面上、与面积成正比的力（压力、粘性切力） | 01 | 要会用 |
| C-23 | 应力张量 | stress tensor | 一点处九个应力分量（因力矩平衡对称，六个独立），描述该点各方向的受力状态 | 01 | 要认识（13 讲展开） |
| C-24 | 空化 | cavitation | 局部压强降到饱和蒸汽压以下时液体汽化、气泡溃灭并破坏壁面的现象 | 01 | 要认识（18 讲汽蚀） |
| C-25 | 静压强 | hydrostatic pressure | 静止流体中作用在单位面积上的法向压力，是标量场 | 02 | 要会用 |
| C-26 | 等压面 | isobaric surface | 压强处处相等的空间曲面；静止流体中等压面垂直于质量力 | 02 | 要会用 |
| C-27 | 欧拉平衡微分方程 | Euler's equilibrium equations | $\nabla p=\rho\mathbf f$，静止流体中压强梯度与单位体积质量力相等 | 02 | 要会用 |
| C-28 | 绝对压强 | absolute pressure | 以绝对真空为零点的压强，气体状态方程必须用它 | 02 | 要会用 |
| C-29 | 表压强 | gauge pressure | 以当地大气压为零点的压强，$p_g=p_{\text{abs}}-p_{\text{atm}}$ | 02 | 要会用 |
| C-30 | 真空度 | vacuum | 绝对压强低于大气压时的差额，$p_v=p_{\text{atm}}-p_{\text{abs}}$，为正值 | 02 | 要会用 |
| C-31 | 真空高度 | vacuum head | 真空度折算的液柱高度，$h_v=p_v/(\rho g)$ | 02 | 要会用 |
| C-32 | 测压管高度 | piezometric head | $p/(\rho g)$，压强折算的液柱高度，画水头线时用 | 02 | 要认识（06 讲） |
| C-33 | 帕斯卡原理 | Pascal's principle | 密闭液体表面压强的改变等值传递到液体各处 | 02 | 要会用 |
| C-34 | 连通器 | communicating vessels | 底部连通的容器；同种流体、静止、自由面压强相同时液面等高 | 02 | 要会用 |
| C-35 | U 形管测压计 | U-tube manometer | 用工作液柱高差读压强的液柱式仪表，可测正压、负压与压差 | 02 | 要会用 |
| C-36 | 压差计 | differential manometer | 两端各接一点的 U 管，读数对应 $(\rho_m-\rho_f)gh$ | 02 | 要会用 |
| C-37 | 斜管微压计 | inclined manometer | 斜置测压管，读数放大 $1/\sin\alpha$，用于微小压差 | 02 | 要会用 |
| C-38 | 总压力 | resultant pressure force | 某面上静水压力的合力，单位 N | 03 | 要会用 |
| C-39 | 压力中心 | center of pressure | 总压力作用线与作用面的交点，总在形心下方 | 03 | 要会用 |
| C-40 | 压强棱柱 | pressure prism | 把各点压强画成垂直线段所围成的图形；它的体积等于总压力 | 03 | 要认识 |
| C-41 | 压力体 | pressure body | 曲面、铅直柱面与自由面围成的体积；实压力体向下、虚压力体向上 | 03 | 要会用 |
| C-42 | 浮力（阿基米德原理） | buoyancy / Archimedes' principle | 竖直向上的合力，等于物体排开液体的重量，作用线过浮心 | 03 | 要会用 |
| C-43 | 浮心 | center of buoyancy | 排开液体体积的形心，浮力的作用点 | 03 | 要会用 |
| C-44 | 稳心 | metacenter | 浮体微倾后新浮力作用线与原中心线的交点 | 03 | 要会用 |
| C-45 | 定倾半径 | metacentric radius | $r=I/V$，水线面惯性矩与排水体积之比 | 03 | 要会用 |
| C-46 | 稳心高度 | metacentric height | $GM=r-(z_G-z_B)$；$GM>0$ 稳定 | 03 | 要会用 |
| C-47 | 水线面惯性矩 | waterplane moment of inertia | 浮体与自由面交面对倾斜轴的惯性矩 $I$；矩形为 $LB^3/12$ | 03 | 要会用 |
| C-48 | 相对平衡 | relative equilibrium | 容器作等加速或等角速运动时，流体相对容器静止的状态 | 03 | 要会用 |
| C-49 | 拉格朗日法 | Lagrangian description | 以质点为对象，描述每个质点的位置随时间的变化 | 04 | 要认识 |
| C-50 | 欧拉法 | Eulerian description | 以空间点为对象，给出速度场 $\mathbf v(\mathbf x,t)$；工程通用 | 04 | 要会用 |
| C-51 | 质点导数 | material derivative | $\mathrm D\mathbf v/\mathrm Dt=\partial\mathbf v/\partial t+(\mathbf v\cdot\nabla)\mathbf v$，质点加速度 | 04 | 要会用 |
| C-52 | 定常流动 | steady flow | 速度场不随时间变，$\partial\mathbf v/\partial t=0$；不等于均匀 | 04 | 要会用 |
| C-53 | 流线 | streamline | 同一时刻的速度方向包络线，其上切线即速度方向；不交不相折 | 04 | 要会用 |
| C-54 | 迹线 | pathline | 单个质点的运动轨迹 | 04 | 要会用 |
| C-55 | 脉线 | streakline | 同一时刻通过空间同一点的全部质点的连线 | 04 | 要认识 |
| C-56 | 流管/流束/总流 | stream tube / filament / total flow | 流线围成的管、管内流体、全部流束的集合 | 04 | 要会用 |
| C-57 | 过流断面与湿周 | cross-section / wetted perimeter，$A$、$\chi$ | 与流线垂直的断面；断面上流体与壁面接触的周长 | 04 | 要会用 |
| C-58 | 水力半径与当量直径 | hydraulic radius / equivalent diameter，$R$、$D_e$ | $R=A/\chi$，$D_e=4R$；圆管 $R=d/4$ | 04 | 要会用 |
| C-59 | 连续性方程 | continuity equation | 质量守恒的场表述；定常总流 $\rho_1v_1A_1=\rho_2v_2A_2$ | 04 | 要会用 |
| C-60 | 涡量 | vorticity，$\boldsymbol\Omega$ | $\nabla\times\mathbf v$，两倍旋转角速度；判有旋无旋 | 04 | 要会用 |
| C-61 | 有旋/无旋流动 | rotational / irrotational flow | 涡量不为零 / 处处为零；无旋等价于存在速度势 | 04 | 要会用 |
| C-62 | 变形率 | rate of deformation | 速度梯度的对称部分：线变形率与角变形率；粘性应力只与它有关 | 04 | 要认识（13 讲） |
| C-63 | 欧拉运动微分方程 | Euler's equations of motion | $\rho\,\mathrm D\mathbf v/\mathrm Dt=\rho\mathbf f-\nabla p$，理想流体的动量方程 | 05 | 要会用 |
| C-64 | 伯努利方程 | Bernoulli equation | 沿流线机械能守恒：$p/\rho+v^2/2+gz=C$ | 05 | 要会用 |
| C-65 | 水头 | head | 单位重量流体的能量，单位 m：压力水头、速度水头、位置水头 | 05 | 要会用 |
| C-66 | 驻点与滞止压强 | stagnation point / stagnation pressure | 速度降为零处；该处压强 $p_0=p+\rho v^2/2$ | 05 | 要会用 |
| C-67 | 动压 | dynamic pressure | $\rho v^2/2$，与速度平方成正比；水面 2 m/s 约 2 kPa | 05 | 要会用 |
| C-68 | 皮托管 | Pitot tube | 用总压与静压之差测点速度的仪器 | 05 | 要会用 |
| C-69 | 文丘里管 | Venturi meter | 收缩—喉部—扩大的流量计，用压差算流量 | 05 | 要会用 |
| C-70 | 托里拆利公式 | Torricelli's law | 小孔出流 $v=\sqrt{2gh}$ | 05 | 要会用 |
| C-71 | 流量系数 | discharge coefficient，$C_d$ | $Q=C_dA\sqrt{2gh}$；$C_d=C_cC_v$，孔口约 0.60~0.62 | 05 | 要会用 |
| C-72 | 总流能量方程 | energy equation for a total flow | 伯努利方程加损失、动能修正与外加功后的工程形式 | 06 | 要会用 |
| C-73 | 沿程损失 | friction loss，$h_f$ | 流体与管壁及内部剪切造成的损失，沿程连续产生 | 06 | 要会用 |
| C-74 | 局部损失 | minor loss，$h_j$ | 弯头、阀门、突扩突缩等局部几何变化造成的损失 | 06 | 要会用 |
| C-75 | 动能修正系数 | kinetic energy correction factor，$\alpha$ | $\alpha=\int u^3\mathrm dA/(\bar v^3A)$；层流 2、湍流约 1.06 | 06 | 要会用 |
| C-76 | 总水头线 | energy grade line，EGL | $z+p/\rho g+\alpha\bar v^2/2g$ 沿程的包络线；除泵外只降不升 | 06 | 要会用 |
| C-77 | 测压管水头线 | hydraulic grade line，HGL | $z+p/\rho g$ 沿程的包络线；比 EGL 低一个速度水头，可升可降 | 06 | 要会用 |
| C-78 | 水力坡度 | hydraulic gradient，$J$ | $J=h_f/L$，每米管长损失的水头，无量纲 | 06 | 要会用 |
| C-79 | 泵扬程与功率 | pump head / power | 扬程是泵给单位重量流体的能量；$P_e=\rho gQH_p$，轴功率 $=P_e/\eta$ | 06 | 要会用 |
| C-80 | 系统与控制体 | system / control volume | 系统是固定质量的流体团；控制体是固定的空间区域，流体穿过其边界 | 07 | 要会用 |
| C-81 | 雷诺输运定理 | Reynolds transport theorem | 把"系统某量的变化率"换成"控制体内积累 + 穿过控制面的净流出" | 07 | 要会用 |
| C-82 | 动量方程 | momentum equation | $\sum\mathbf F=\rho Q(\mathbf v_2-\mathbf v_1)$，矢量守恒式 | 07 | 要会用 |
| C-83 | 动量修正系数 | momentum correction factor，$\beta$ | $\beta=\int u^2\mathrm dA/(\bar v^2A)$；层流 4/3、湍流约 1.02 | 07 | 要认识 |
| C-84 | 动量矩方程 | moment-of-momentum equation | $\sum M=\rho Q(r_2v_{\theta2}-r_1v_{\theta1})$，求转矩 | 07 | 要会用 |
| C-85 | 相似三条件 | geometric / kinematic / dynamic similarity | 几何（长度成比例）、运动（速度成比例）、动力（力成比例）；动力相似是本质 | 08 | 要会用 |
| C-86 | 雷诺数 | Reynolds number，$Re$ | $Re=vL/\nu$，惯性力与粘性力之比；判层流/湍流、粘性相似 | 08 | 要会用 |
| C-87 | 弗劳德数 | Froude number，$Fr$ | $Fr=v/\sqrt{gL}$，惯性力与重力之比；明渠、船模的重力相似准则 | 08 | 要会用 |
| C-88 | 欧拉数 | Euler number，$Eu$ | $Eu=\Delta p/(\rho v^2)$，压力与惯性力之比；压差主导与空化 | 08 | 要认识 |
| C-89 | 韦伯数 | Weber number，$We$ | $We=\rho v^2L/\sigma$，惯性力与表面张力之比；液滴、气泡、喷雾 | 08 | 要认识 |
| C-90 | 牛顿数 | Newton number，$Ne$ | $Ne=F/(\rho L^2v^2)$，一般准则：各力与惯性力之比都相同才动力相似 | 08 | 要认识 |
| C-91 | π 定理 | Buckingham $\pi$ theorem | $n$ 个变量、量纲矩阵秩为 $m$，则可化为 $n-m$ 个无量纲数 | 08 | 要会用 |
| C-92 | 量纲齐次性 | dimensional homogeneity | 物理方程两边各项量纲必须相同；由此可定出函数形式 | 08 | 要会用 |
| C-93 | 自模区 | self-similar / self-modeling region | $Re$ 足够大后阻力系数几乎不随 $Re$ 变，模型不必严格同 $Re$ | 08 | 要会用 |
| C-94 | 层流与湍流 | laminar / turbulent flow | 分层不掺混 / 剧烈掺混并脉动；圆管以 $Re=2300$（下临界）分界 | 09 | 要会用 |
| C-95 | 粘性底层 | viscous sublayer | 紧贴壁面、近似层流的薄层；其厚度与粗糙度共同决定阻力特性 | 09 | 要会用 |
| C-96 | 水力光滑/粗糙 | hydraulically smooth / rough | 粗糙度被粘性底层盖住 / 粗糙元主导阻力 | 09 | 要会用 |
| C-97 | 相对粗糙度 | relative roughness，$\varepsilon/d$ | 绝对粗糙度与管径之比，湍流 $\lambda$ 的第二个自变量 | 09 | 要会用 |
| C-98 | 沿程阻力系数 | Darcy friction factor，$\lambda$ | 达西公式中的系数；层流 $64/Re$，湍流查科尔布鲁克/莫迪图 | 09 | 要会用 |
| C-99 | 莫迪图 | Moody chart | $\lambda$ 随 $Re$ 与 $\varepsilon/d$ 变化的双对数图 | 09 | 要会用 |
| C-100 | 当量直径 | equivalent diameter，$D_e$ | $D_e=4A/\chi$，把非圆断面化为圆管计算 | 09 | 要会用 |
| C-101 | 局部阻力系数 | minor loss coefficient，$\zeta$ | 局部损失 $h_j=\zeta v^2/2g$ 中的系数；必须核对基于哪个速度 | 10 | 要会用 |
| C-102 | 波达–卡诺损失 | Borda-Carnot loss | 突扩损失 $(v_1-v_2)^2/2g$，由动量方程与能量方程联立推出 | 10 | 要会用 |
| C-103 | 当量长度 | equivalent length，$L_e$ | $L_e=\zeta d/\lambda$，把管件折算成直管长度 | 10 | 要会用 |
| C-104 | 管路阻抗 | pipe impedance，$S$ | $h=SQ^2$；串联相加，并联按 $1/\sqrt S$ 相加 | 10 | 要会用 |
| C-105 | 长管与短管 | long / short pipe | 按 $L/d$ 与“局部损失能否忽略”划分，$1000$ 与 $100$ 是两个参考界 | 10 | 要认识 |
| C-106 | 虹吸 | siphon | 靠大气压把水压过高于上游水面的顶点；顶点为真空，高度受空化与析气限制 | 10 | 要会用 |
| C-107 | 边界层 | boundary layer | 紧贴壁面、粘性不可忽略的薄层；层外按理想流体处理 | 11 | 要会用 |
| C-108 | 位移厚度与动量损失厚度 | displacement / momentum thickness，$\delta^*$、$\theta$ | 流量与动量通量的亏损，由积分定义，不依赖 0.99U 的人为约定 | 11 | 要会用 |
| C-109 | 转捩 | transition | 边界层由层流变为湍流；平板临界 $Re_x\approx5\times10^5$ | 11 | 要会用 |
| C-110 | 边界层分离 | separation | 逆压梯度下壁面剪应力降为零、流体脱壁形成回流 | 11 | 要会用 |
| C-111 | 摩擦阻力与压差阻力 | skin friction / form drag | 前者来自壁面剪应力，后者来自前后压差；细长体与钝体各主一种 | 11 | 要会用 |
| C-112 | 阻力危机 | drag crisis | 圆球在 $Re\approx3\times10^5$ 时边界层提前转捩、分离后移、$C_D$ 陡降 | 11 | 要会用 |
| C-113 | 速度势 | velocity potential，$\phi$ | 无旋流中存在，$\mathbf v=\nabla\phi$；不可压时满足拉普拉斯方程 | 12 | 要会用 |
| C-114 | 流函数 | stream function，$\psi$ | 二维不可压流中存在，$u=\partial\psi/\partial y$、$v=-\partial\psi/\partial x$；等值线即流线 | 12 | 要会用 |
| C-115 | 流网 | flow net | 等势线与流线构成的正交网格 | 12 | 要认识 |
| C-116 | 源与汇 | source / sink | $v_r=m/(2\pi r)$，原点为奇点；与均匀流叠加得半体绕流 | 12 | 要会用 |
| C-117 | 偶极子 | doublet | 源汇无限接近的极限；与均匀流叠加得圆柱绕流 | 12 | 要会用 |
| C-118 | 点涡 | free vortex | $v_\theta=\Gamma/(2\pi r)$，除原点外处处无旋 | 12 | 要会用 |
| C-119 | 环量 | circulation，$\Gamma$ | 沿闭合曲线的速度线积分；有环量就有升力 | 12 | 要会用 |
| C-120 | 库塔–儒可夫斯基定理 | Kutta–Joukowski theorem | 单位展长升力 $L=\rho U\Gamma$，与物体形状无关 | 12 | 要会用 |
| C-121 | 达朗贝尔佯谬 | d'Alembert's paradox | 无粘无旋绕流阻力为零；真实阻力来自分离与粘性 | 12 | 要会用 |
| C-122 | 本构关系 | constitutive relation | 牛顿流体：$\sigma_{ij}=-p\delta_{ij}+\mu(\partial u_i/\partial x_j+\partial u_j/\partial x_i)$ | 13 | 要会用 |
| C-123 | N-S 方程 | Navier-Stokes equations | $\rho\,\mathrm D\mathbf v/\mathrm Dt=\rho\mathbf f-\nabla p+\mu\nabla^2\mathbf v$（不可压、常粘度） | 13 | 要会用 |
| C-124 | 雷诺分解 | Reynolds decomposition | $u=\bar u+u'$，时均 + 脉动；用于得到时均方程 | 13 | 要会用 |
| C-125 | 雷诺应力 | Reynolds stress，$\tau_t=-\rho\overline{u'v'}$ | 脉动相关的统计量；在时均方程中起粘性应力作用，可大几百倍 | 13 | 要会用 |
| C-126 | 涡粘与混合长度 | eddy viscosity / mixing length | $\nu_t=l^2\lvert\mathrm d\bar u/\mathrm dy\rvert$，$l=\kappa y$；模型而非定律 | 13 | 要认识 |
| C-127 | 摩擦速度 | friction velocity，$u_*$ | $u_*=\sqrt{\tau_w/\rho}=\bar v\sqrt{\lambda/8}$，壁面湍流的特征速度 | 13 | 要会用 |
| C-128 | 对数律 | law of the wall | $u/u_*=\frac1\kappa\ln(yu_*/\nu)+B$，$\kappa\approx0.41$、$B\approx5$ | 13 | 要会用 |
| C-129 | 声速（可压缩） | speed of sound | $c=\sqrt{(\partial p/\partial\rho)_s}=\sqrt{\gamma RT}$，只依赖温度 | 14 | 要会用 |
| C-130 | 滞止参数 | stagnation quantities，$T_0$、$p_0$、$\rho_0$ | 气流等熵减速到零时的参数；$T_0/T=1+\frac{\gamma-1}{2}Ma^2$ | 14 | 要会用 |
| C-131 | 临界参数 | critical quantities，$T^*$、$p^*$、$A^*$ | $Ma=1$ 时的参数；$p^*/p_0=0.5283$（空气） | 14 | 要会用 |
| C-132 | 壅塞 | choking | 喉部达到 $Ma=1$ 后流量不再随背压增大 | 14 | 要会用 |
| C-133 | 缩放喷管 | Laval nozzle | 先收缩到喉部 $Ma=1$，再扩张加速到超声速 | 14 | 要会用 |
| C-134 | 正激波 | normal shock | 超音速气流突变为亚音速的极薄层；总压必降、熵增 | 14 | 要会用 |
| C-135 | 收缩断面 | vena contracta | 孔口外射流截面最小处；收缩系数 $C_c=A_c/A\approx0.64$ | 15 | 要会用 |
| C-136 | 流速系数与流量系数 | $C_v$ / $C_d$ | $C_v=v/v_{th}\approx0.97$，$C_d=C_cC_v\approx0.62$（薄壁圆孔） | 15 | 要会用 |
| C-137 | 管嘴 | short nozzle | 外接短管；收缩断面真空约 $-0.75H$，$C_d=0.82$，但 $H\le9\sim10$ m | 15 | 要会用 |
| C-138 | 容器泄空 | tank draining | 变水头出流；$t\propto\sqrt H$，后段变慢（半水位占 29.3% 时间） | 15 | 要会用 |
| C-139 | 水击 | water hammer | 关阀引起压力波在管内往返，压强骤升；可分直接/间接 | 15 | 要会用 |
| C-140 | 相长与两类水击 | period，$2L/c$ | 关阀时间短于相长为直接水击（全压），否则为间接水击（折减） | 15 | 要会用 |
| C-141 | 启闭力（取矩法） | gate lifting force | $F=P(z_D-z_h)/l_F$；启闭力不是水压力本身 | 16 | 要会用 |
| C-142 | 弧形闸门 | radial gate | 曲面水压力均过圆心，对圆心铰力矩为零；仅需克服自重与摩擦 | 16 | 要会用 |
| C-143 | 等效重力 | effective gravity，$\mathbf g_{\text{eff}}=\mathbf g-\mathbf a$ | 相对静止时惯性力当质量力；自由面垂直于 $\mathbf g_{\text{eff}}$ | 16 | 要会用 |
| C-144 | 相对静止自由面 | free surface in a moving frame | 等加速：$\tan\theta=a/g$；等角速旋转：$z=\omega^2r^2/2g$（抛物面） | 16 | 要会用 |
| C-145 | 稳心与稳心高度 | metacentre / metacentric height，$GM$ | $r=I/V$，$GM=r+z_B-z_G>0$ 才稳定；圆柱 $r=D^2/(16T)$ | 16 | 要会用 |
| C-146 | 三方程分工 | 连续性 / 能量 / 动量 | 连续性管流量分配，能量管压强与水头（标量），动量管力（矢量） | 17 | 要会用 |
| C-147 | 出口速度头与出口损失的记账 | exit head vs exit loss | 两者必居其一、不能叠；$\zeta_{\text{out}}=1.0$ 就是速度头本身 | 17 | 要会用 |
| C-148 | 泄空速算 | draining shortcut | $t=2V/Q_0$（平均流量为初值一半），与积分结果精确相等 | 17 | 要会用 |
| C-149 | 弯管合力性质（等径无损） | resultant of a bend | $R=2\sin\frac\alpha2(p_1A+\rho Qv)$，方向 $\theta=90^\circ-\alpha/2$ | 17 | 要会用 |
| C-150 | 泵的工作点 | operating point | 泵曲线 $H_0-aQ^2$ 与管路曲线 $z+SQ^2$ 的交点，$Q=\sqrt{(H_0-z)/(a+S)}$ | 18 | 要会用 |
| C-151 | 管路阻抗 | pipe resistance，$S$ | $H=z+SQ^2$；$S\propto d^{-4}\sim d^{-5}$，管径最敏感 | 18 | 要会用 |
| C-152 | 相似定律（变速） | affinity laws | $Q\propto n$、$H\propto n^2$；有静扬程时流量降得比转速快 | 18 | 要会用 |
| C-153 | 汽蚀与汽蚀余量 | cavitation / NPSH | $\mathrm{NPSH}_a\ge\mathrm{NPSH}_r+0.5$；低于汽化压时气泡溃灭冲击叶片 | 18 | 要会用 |
| C-154 | 允许吸上真空高度 | allowable suction lift，$[H_s]$ | $(p_{\text{atm}}-p_v)/\rho g-\mathrm{NPSH}_r-h_{f,s}-0.5$；海拔与水温都要扣 | 18 | 要会用 |
| C-155 | 调压井与空气罐 | surge tank / air vessel | 水击防护：给压力波一个去处；缓闭则是减慢流速变化 | 18 | 要认识 |
| C-156 | 节点水头法与 Hardy Cross | 管网计算 | 分支管用 $\sum Q=0$ 试算节点水头；环状管用 $\sum h_f=0$ 迭代 | 18 | 要认识 |
| C-157 | π 定理五步 | Buckingham pi | 列变量 → 量纲矩阵 → 求秩 $m$ → $n-m$ 个 π 项 → 整理成习惯形式 | 19 | 要会用 |
| C-158 | 自模区 | self-similar / fully rough region | 高 $Re$ 时 $C_D$ 几乎不变；可放松 $Re$ 相等要求 | 19 | 要会用 |
| C-159 | 变态模型 | distorted model | 水平与垂向比尺不同；保证整体量，牺牲局部流态 | 19 | 要认识 |
| C-160 | Froude 法船模换算 | Froude scaling of ship resistance | 拆 $C_r=C_t-C_f$，搬 $C_r$ 到实船，重组 $C_t$ | 19 | 要会用 |
| C-161 | 半体（Rankine 半体） | Rankine half-body | 源+均匀流的驻点流线；驻点 $m/(2\pi U)$、半宽 $m/(2U)$ | 20 | 要会用 |
| C-162 | 势流与边界层的接力 | potential-flow / boundary-layer patching | 层外用势流给压强，壁面用边界层给剪应力，分离后用实验 $C_D$ | 20 | 要会用 |
| C-163 | 圆柱表面分离点 | separation point on a cylinder | 层流约 $80^\circ\sim85^\circ$、湍流约 $110^\circ\sim120^\circ$ | 20 | 要会用 |
| C-164 | 喷管设计两个数 | nozzle sizing | $A^*$ 定流量（$\dot m=0.0404A^*p_0/\sqrt{T_0}$），$A_e/A^*$ 定马赫数 | 21 | 要会用 |
| C-165 | 过膨胀与欠膨胀 | over/under-expanded | $p_e<p_b$ 为过膨胀（外部斜激波）；$p_e>p_b$ 为欠膨胀（膨胀波扇） | 21 | 要会用 |
| C-166 | 内部激波可站判据 | standing normal shock criterion | $\pi(M_e)(p_2/p_1)$ 须低于 $p^*/p_0=0.5283$：$M_e=2$ 站不住、$M_e=3$ 站得住 | 21 | 要会用 |
| C-167 | Fanno 流 | Fanno flow | 等截面绝热有摩擦；摩擦把 $M$ 推向 1，$4fL^*/D$ 在 $M=1$ 归零 | 21 | 要会用 |
| C-168 | 激波管 | shock tube | 膜片破裂后激波、膨胀波、接触面三个波系在 $x$–$t$ 图上传播 | 21 | 要认识 |
| C-169 | 曼宁公式 | Manning equation | $v=\frac1nR^{2/3}J^{1/2}$；$n$ 为经验粗糙系数 | 22 | 要会用 |
| C-170 | 明渠弗劳德数 | $Fr=v/\sqrt{gh}$ | $<1$ 缓流、$>1$ 急流；与浅水波速比，同构于 $Ma$ | 22 | 要会用 |
| C-171 | 比能与临界水深 | specific energy / critical depth | $E=h+q^2/(2gh^2)$，U 形；$h_c=(q^2/g)^{1/3}$、$E_{min}=1.5h_c$ | 22 | 要会用 |
| C-172 | 水跃 | hydraulic jump | 急→缓的突变；用动量方程求共轭水深，$h_f$ 由能量方程反算 | 22 | 要会用 |
| C-173 | 堰流 | weir flow | $Q=mb\sqrt{2g}H^{3/2}$；薄壁堰 $m\approx0.42$、宽顶堰 0.32~0.385 | 22 | 要会用 |

## 公式

| 编号 | 公式 | 符号含义 | 适用条件 | 出处 |
|---|---|---|---|---|
| F-01 | $\tau=\mu\dfrac{\mathrm du}{\mathrm dy}$ | $\tau$ 切应力，$\mu$ 动力粘度，$\mathrm du/\mathrm dy$ 速度梯度 | 一维剪切流动、牛顿流体、层流；湍流需时均 | 01 §4.2 |
| F-02 | $\nu=\dfrac{\mu}{\rho}$ | $\nu$ 运动粘度，$\rho$ 密度 | 定义式，无附加条件 | 01 §4.3 |
| F-03 | $K=-\dfrac{\mathrm dp}{\mathrm dV/V}$，$\dfrac{\lvert\Delta\rho\rvert}{\rho}\approx\dfrac{\Delta p}{K}$ | $K$ 体积模量，$p$ 压强，$V$ 体积 | 等温小变化；水 $K\approx2.19\ \mathrm{GPa}$ | 01 §5.1 |
| F-04 | $\rho=\dfrac{p}{RT}$ | $R$ 气体常数，$T$ 热力学温度 | 理想气体（低压、远离临界点） | 01 §3 |
| F-05 | $c=\sqrt{\gamma RT}$ | $\gamma$ 比热比，空气 $\gamma=1.4$、$R=287$ | 理想气体等熵声速 | 01 §5.3 |
| F-06 | $\dfrac{\rho}{\rho_0}=\left(1+\dfrac{\gamma-1}{2}Ma^2\right)^{-\frac{1}{\gamma-1}}$ | $\rho_0$ 滞止密度 | 一维等熵流动 | 01 §5.3 |
| F-07 | $\Delta p=\dfrac{2\sigma}{R}$（球面），$\dfrac{\sigma}{R}$（柱面） | $R$ 曲率半径 | 静止液面、忽略重力影响 | 01 §6.1 |
| F-08 | $h=\dfrac{2\sigma\cos\theta}{\rho g r}$ | $r$ 圆管半径，$\theta$ 接触角 | 圆管毛细上升，管内液面为球冠 | 01 §6.2 |
| F-09 | $h=\dfrac{2\sigma\cos\theta}{\rho g d}$ | $d$ 平行板间距 | 两平行板间的毛细上升（曲率半径为 $d$，不是 $d/2$） | 01 §6.2 |
| F-10 | $\dfrac{M}{M_0}=\dfrac{1}{\sqrt{1-\varepsilon^2}}$ | $\varepsilon$ 轴承偏心率，$M_0$ 同心时的力矩 | 偏心轴承，间隙 $\delta(\theta)=\delta_0(1-\varepsilon\cos\theta)$，油膜连续 | 01 §4.4 |
| F-11 | $\nabla p=\rho\mathbf f$ | $p$ 压强，$\rho$ 密度，$\mathbf f$ 单位质量质量力 | 静止流体、连续介质 | 02 §2.1 |
| F-12 | $p=p_0+\rho gh$ | $p_0$ 自由面压强，$h$ 从自由面向下的深度 | 重力场、均质不可压缩、静止；气体在高度差不大时近似可用 | 02 §3.1 |
| F-13 | $p=p_0\exp\left(-\dfrac{gz}{RT}\right)$ | $z$ 高程，$R$ 气体常数，$T$ 热力学温度 | 等温大气（高度差大时用） | 02 §3.3 |
| F-14 | $p_{\text{abs}}=p_{\text{atm}}+p_g$；$p_v=p_{\text{atm}}-p_{\text{abs}}$ | $p_g$ 表压，$p_v$ 真空度 | 定义式；真空度只在 $p_{\text{abs}}<p_{\text{atm}}$ 时使用 | 02 §4.1 |
| F-15 | $h_v=\dfrac{p_v}{\rho g}$ | $h_v$ 真空高度 | 定义式 | 02 §4.1 |
| F-16 | $\Delta p=(\rho_m-\rho_f)gh$ | $\rho_m$ 工作液密度，$\rho_f$ 管内流体密度，$h$ 两液面高差 | U 管压差计，连接管充满管内流体 | 02 §5.4 |
| F-17 | $l=\dfrac{h}{\sin\alpha}$，$\Delta p=\rho g l\sin\alpha$ | $l$ 斜管读数，$\alpha$ 倾角 | 斜管微压计；测气体压差时忽略管内气体自重 | 02 §5.5 |
| F-18 | $P=\rho gh_cA$ | $h_c$ 形心竖直深度，$A$ 平面面积 | 平面、静止、均质流体；各点压力平行 | 03 §2.1 |
| F-19 | $y_D=y_c+\dfrac{J_c}{y_cA}$ | $y$ 沿平面自自由面交线向下，$J_c$ 对过形心平行轴的惯性矩 | 平面总压力的作用点；$y_c>0$ | 03 §2.3 |
| F-20 | $P_x=\rho gh_{c'}A'$ | $A'$ 铅直投影面积，$h_{c'}$ 其形心深度 | 曲面水平分量，等于投影面上的总压力 | 03 §3.2 |
| F-21 | $P_z=\rho gV_{\text{压}}$ | $V_{\text{压}}$ 压力体体积 | 曲面垂直分量；实压力体向下、虚压力体向上 | 03 §3.2 |
| F-22 | $F_b=\rho gV_{\text{排}}$ | $V_{\text{排}}$ 排开液体体积 | 阿基米德原理；作用线过浮心 | 03 §4.1 |
| F-23 | $r=\dfrac IV$，$GM=r-(z_G-z_B)$ | $I$ 水线面惯性矩，$V$ 排水体积，$z_G/z_B$ 重心/浮心高度 | 浮体小角度稳定性；$GM>0$ 稳定 | 03 §4.3 |
| F-24 | $\tan\alpha=\dfrac ag$ | $a$ 水平加速度，$\alpha$ 自由面与水平面夹角 | 等加速直线运动容器的自由面 | 03 §5.2 |
| F-25 | $z=\dfrac{\omega^2r^2}{2g}+C$，$C=H-\dfrac{\omega^2R^2}{4g}$ | $\omega$ 角速度，$H$ 静止水位，$R$ 圆筒半径 | 等角速旋转容器；$C$ 由体积守恒定 | 03 §5.3 |
| F-26 | $\mathbf a=\dfrac{\partial\mathbf v}{\partial t}+(\mathbf v\cdot\nabla)\mathbf v$ | 第一项当地加速度，第二项迁移加速度 | 质点加速度的定义 | 04 §1.3 |
| F-27 | $\dfrac{\mathrm dx}{u}=\dfrac{\mathrm dy}{v}=\dfrac{\mathrm dz}{w}$ | 速度分量 $u,v,w$ | 流线微分方程（$t$ 固定） | 04 §2.2 |
| F-28 | $\dfrac{\partial\rho}{\partial t}+\nabla\cdot(\rho\mathbf v)=0$；不可压 $\nabla\cdot\mathbf v=0$ | $\rho$ 密度，$\mathbf v$ 速度 | 连续介质、无源无汇；定常且不可压时退化为散度为零 | 04 §4.1 |
| F-29 | $\rho_1v_1A_1=\rho_2v_2A_2$；不可压 $v_1A_1=v_2A_2=Q$ | $A$ 过流断面面积，$v$ 平均流速 | 定常、缓变流断面；分支时 $\sum Q_{\text{入}}=\sum Q_{\text{出}}$ | 04 §4.2 |
| F-30 | $\boldsymbol\Omega=\nabla\times\mathbf v$，$\omega_z=\dfrac12\left(\dfrac{\partial v}{\partial x}-\dfrac{\partial u}{\partial y}\right)$ | $\boldsymbol\Omega$ 涡量，$\omega_z$ 旋转角速度 | 二维时只剩 $z$ 分量；$\boldsymbol\Omega=0$ 为无旋 | 04 §5.1 |
| F-31 | $R=\dfrac{A}{\chi}$，$D_e=4R$ | $A$ 断面面积，$\chi$ 湿周 | 定义式；圆管 $R=d/4$、$D_e=d$ | 04 §3.1 |
| F-32 | $\rho\dfrac{\mathrm D\mathbf v}{\mathrm Dt}=\rho\mathbf f-\nabla p$ | $\mathbf f$ 单位质量质量力，$p$ 压强 | 理想流体（无粘）；有粘时加粘性项（13 讲） | 05 §1.1 |
| F-33 | $p+\dfrac{\rho v^2}{2}+\rho gz=C$；$\dfrac{p}{\rho g}+\dfrac{v^2}{2g}+z=H$ | $C$、$H$ 沿流线为常数 | 定常、不可压、无粘、沿同一流线、无外功；无旋时常数全场相同 | 05 §2.2 |
| F-34 | $v=\sqrt{\dfrac{2(p_0-p)}{\rho}}=\sqrt{\dfrac{2\Delta p}{\rho}}$ | $p_0$ 滞止压强，$p$ 静压 | 驻点/皮托管；不可压（$Ma<0.3$） | 05 §4.1 |
| F-35 | $v_1=\sqrt{\dfrac{2(p_1-p_2)}{\rho\left[(A_1/A_2)^2-1\right]}}$ | $A_1$ 粗管面积，$A_2$ 喉部面积 | 水平文丘里管；实际乘流量系数 $C_d$ | 05 §4.2 |
| F-36 | $v=\sqrt{2gh}$，$Q=C_dA\sqrt{2gh}$ | $h$ 水面到孔心的高差 | 小孔/管嘴出流，容器远大于孔口 | 05 §4.3 |
| F-37 | $z_1+\dfrac{p_1}{\rho g}+\dfrac{\alpha_1\bar v_1^2}{2g}+H_p=z_2+\dfrac{p_2}{\rho g}+\dfrac{\alpha_2\bar v_2^2}{2g}+H_t+h_w$ | $H_p$ 泵扬程，$H_t$ 水轮机水头，$h_w$ 损失 | 定常、不可压、两断面间有损失/外功；断面取在缓变流处 | 06 §1.2 |
| F-38 | $\alpha=\dfrac{\int_A u^3\,\mathrm dA}{\bar v^3A}$ | $u$ 点流速，$\bar v$ 断面平均流速 | 定义式；层流 2.0，1/7 律约 1.06 | 06 §2.1 |
| F-39 | $h_f=\lambda\dfrac{L}{d}\dfrac{\bar v^2}{2g}$ | $\lambda$ 沿程阻力系数，$L$ 管长，$d$ 管径 | 圆管沿程损失；非圆管用当量直径 | 06 §6 |
| F-40 | $h_j=\zeta\dfrac{\bar v^2}{2g}$ | $\zeta$ 局部阻力系数 | 弯头、阀门、突扩突缩等；查表取 $\zeta$ | 06 §6 |
| F-41 | $P_e=\rho gQH_p$，$P_{\text{轴}}=P_e/\eta$；水轮机 $P=\rho gQH_t\eta$ | $\eta$ 效率 | 泵/水轮机功率核算 | 06 §4.2 |
| F-42 | $J=\dfrac{h_f}{L}=\dfrac{\lambda}{d}\dfrac{\bar v^2}{2g}$ | $J$ 水力坡度 | 定义式；管径不变时测压管坡度与它相等 | 06 §3.3 |
| F-43 | $\dfrac{\mathrm d}{\mathrm dt}\int_{V_{\text{sys}}}\phi\mathrm dV=\dfrac{\partial}{\partial t}\int_{V_{\text{CV}}}\phi\mathrm dV+\oint_{A_{\text{CS}}}\phi\,(\mathbf v\cdot\mathbf n)\mathrm dA$ | $\phi$ 单位体积携带的量 | 雷诺输运定理；定常时第一项为零 | 07 §2.1 |
| F-44 | $\sum\mathbf F=\rho Q(\beta_2\mathbf v_2-\beta_1\mathbf v_1)$ | $\beta$ 动量修正系数，一般取 1 | 定常、控制体；合外力含进出口压力、重力、壁面反力 | 07 §3.1 |
| F-45 | $F=\rho Qv(1-\cos\beta)$；移动叶片 $F=\rho Q(v-u)(1-\cos\beta)$ | $\beta$ 射流偏转角，$u$ 叶片速度 | 射流冲击力；$u=v/2$ 时功率最大 | 07 §4.2 |
| F-46 | $\sum M=\rho Q(r_2v_{\theta2}-r_1v_{\theta1})$；洒水器 $T=\rho Q(v_r-\omega R)R$ | $v_\theta$ 切向速度，$v_r$ 相对速度 | 动量矩；$\omega=0$ 时力矩最大 | 07 §5 |
| F-47 | $Re=\dfrac{\rho vL}{\mu}=\dfrac{vL}{\nu}$ | $L$ 特征长度，$\nu$ 运动粘度 | 粘性相似准则；圆管临界值见 09 讲 | 08 §3.2 |
| F-48 | $Fr=\dfrac{v}{\sqrt{gL}}$ | $g$ 重力加速度 | 重力相似准则；明渠、堰流、船模 | 08 §3.2 |
| F-49 | $Eu=\dfrac{\Delta p}{\rho v^2}$，$We=\dfrac{\rho v^2L}{\sigma}$ | $\Delta p$ 压差，$\sigma$ 表面张力 | 压力相似 / 表面张力相似 | 08 §3.2 |
| F-50 | 雷诺相似：$v_m=v/\lambda$，$Q_m/Q=\lambda$，$F_m/F=1$；弗劳德相似：$v_m=v\sqrt\lambda$，$Q_m/Q=\lambda^{2.5}$，$F_m/F=\lambda^3$ | $\lambda=L_m/L$ 缩尺 | 同种流体；两准则不能同时满足，需 $\nu_m/\nu=\lambda^{1.5}$ | 08 §4 |
| F-51 | $\pi$ 项个数 $=n-m$ | $n$ 变量数，$m$ 量纲矩阵的秩 | π 定理；只给函数形式，不给系数 | 08 §6.2 |
| F-52 | $C_d=\dfrac{F}{\frac12\rho v^2A}$ | $A$ 迎流面积 | 阻力系数；圆球高 $Re$ 时约 0.4~0.55 | 08 §6.3 |
| F-53 | $Q=\dfrac{\pi d^4\Delta p}{128\mu L}$，$\bar v=\dfrac{d^2\Delta p}{32\mu L}$ | $\Delta p$ 两端压差，$\mu$ 动力粘度 | 圆管层流（哈根–泊肃叶）；层流时 $u_{max}=2\bar v$ | 09 §2.3 |
| F-54 | $h_f=\dfrac{32\mu L\bar v}{\rho gd^2}$，$\lambda=\dfrac{64}{Re}$ | $\bar v$ 平均流速 | 圆管层流沿程损失；只与 $Re$ 有关，与粗糙度无关 | 09 §2.4 |
| F-55 | $\dfrac{1}{\sqrt{\lambda}}=-2\log_{10}\left(\dfrac{\varepsilon/d}{3.7}+\dfrac{2.51}{Re\sqrt{\lambda}}\right)$ | $\varepsilon$ 绝对粗糙度 | 科尔布鲁克（隐式，湍流过渡粗糙区）；或查莫迪图 | 09 §4.4 |
| F-56 | $\lambda=\dfrac{0.25}{\left[\log_{10}\left(\dfrac{\varepsilon/d}{3.7}+\dfrac{5.74}{Re^{0.9}}\right)\right]^2}$ | 同上 | 斯瓦米–贾恩显式近似，误差约 1% | 09 §4.4 |
| F-57 | $\lambda=\dfrac{0.3164}{Re^{0.25}}$ | $Re<10^5$ | 布拉修斯式，水力光滑区 | 09 §4.3 |
| F-58 | $h_f=\lambda\dfrac{L}{d}\dfrac{\bar v^2}{2g}$ | $\lambda$ 沿程阻力系数 | 达西–魏斯巴赫；非圆管把 $d$ 换成 $D_e$ | 09 §4.1 |
| F-59 | $h_j=\dfrac{(v_1-v_2)^2}{2g}$，$\zeta_{\text{扩}}=\left(1-\dfrac{A_1}{A_2}\right)^2$ | $v_1$ 小管速度，$v_2$ 大管速度 | 突扩（波达–卡诺）；$A_1/A_2\to0$ 时退化为出口 $\zeta=1$ | 10 §2 |
| F-60 | $L_e=\dfrac{\zeta}{\lambda}d$ | $L_e$ 当量长度 | 把局部损失折成直管；$L_e$ 随 $\lambda$ 变，非常数 | 10 §4 |
| F-61 | $h=SQ^2$；串联 $S=\sum S_i$，并联 $\dfrac{1}{\sqrt{S_{eq}}}=\sum\dfrac{1}{\sqrt{S_i}}$ | $S$ 管路阻抗 | 同径同粗糙度时并联 $Q_1/Q_2=\sqrt{L_2/L_1}$ | 10 §6 |
| F-62 | 真空度 $=h_s+\dfrac{v^2}{2g}+h_{w,1-2}$ | $h_s$ 顶点高出上游水面 | 虹吸；真空度 < $(p_{\text{atm}}-p_v)/\rho g\approx10.1$ m | 10 §7 |
| F-63 | $\delta=\dfrac{5.0x}{\sqrt{Re_x}}$，$C_{f,L}=\dfrac{1.328}{\sqrt{Re_L}}$ | $Re_x=Ux/\nu$ | 平板层流（布拉修斯）；仅零压强梯度 | 11 §3 |
| F-64 | $\delta=\dfrac{0.37x}{Re_x^{1/5}}$，$C_{f,L}=\dfrac{0.074}{Re_L^{1/5}}$ | 同上 | 平板湍流（$1/7$ 律）；$5\times10^5<Re_L<10^7$ | 11 §4 |
| F-65 | $C_{f,L}=\dfrac{0.074}{Re_L^{1/5}}-\dfrac{1700}{Re_L}$ | 同上 | 平板混合边界层；只适用于 $Re_L\gg5\times10^5$ | 11 §4.3 |
| F-66 | $F_D=C_D\dfrac12\rho U^2A$ | $A$ 迎流面积（平板取润湿面积） | 绕流阻力；$C_D$ 查 $Re$ 曲线 | 11 §6 |
| F-67 | $F_D=3\pi\mu dU$（即 $C_D=24/Re$） | $d$ 球直径 | 斯托克斯阻力，$Re<1$；更大 $Re$ 需查图迭代 | 11 §7.2 |
| F-68 | $\mathbf v=\nabla\phi$，$\nabla^2\phi=0$；$u=\dfrac{\partial\psi}{\partial y}$，$v=-\dfrac{\partial\psi}{\partial x}$ | $\phi$ 速度势，$\psi$ 流函数 | 前者要求无旋，后者要求二维不可压；两者同存在时满足柯西–黎曼 | 12 §1–2 |
| F-69 | 源：$\phi=\dfrac{m}{2\pi}\ln r$，$v_r=\dfrac{m}{2\pi r}$；涡：$\phi=\dfrac{\Gamma}{2\pi}\theta$，$v_\theta=\dfrac{\Gamma}{2\pi r}$ | $m$ 源强，$\Gamma$ 环量 | 均为奇点解；原点速度无穷大 | 12 §3 |
| F-70 | $\psi=U\left(r-\dfrac{a^2}{r}\right)\sin\theta$；圆柱表面 $v_\theta=-2U\sin\theta$，$C_p=1-4\sin^2\theta$ | $a$ 圆柱半径 | 均匀流 + 偶极子；前后对称、阻力为零 | 12 §4 |
| F-71 | $\sin\theta_s=-\dfrac{\Gamma}{4\pi Ua}=-\dfrac k2$，$k=\dfrac{\Gamma}{2\pi Ua}$ | $\theta_s$ 驻点角 | 有环量圆柱；$k=2$ 时驻点在底部合并 | 12 §5.2 |
| F-72 | $L=\rho U\Gamma$ | $L$ 单位展长升力 | 库塔–儒可夫斯基；任意截面形状均适用 | 12 §5.3 |
| F-73 | $\rho\dfrac{\mathrm D\mathbf v}{\mathrm Dt}=\rho\mathbf f-\nabla p+\mu\nabla^2\mathbf v$ | $\mu$ 动力粘度 | 不可压、常粘度牛顿流体；有粘项后需四个方程联立 | 13 §1.2 |
| F-74 | $\tau_{xy}=\mu\left(\dfrac{\partial u}{\partial y}+\dfrac{\partial v}{\partial x}\right)$，$\sigma_{xx}=-p+2\mu\dfrac{\partial u}{\partial x}$ | — | 牛顿流体本构；粘性只与变形率有关 | 13 §1.1 |
| F-75 | 库埃特：$u=Uy/h$，$\tau=\mu U/h$；平板泊肃叶：$u=\dfrac{1}{2\mu}\left(-\dfrac{\mathrm dp}{\mathrm dx}\right)y(H-y)$，$Q=\dfrac{H^3}{12\mu}\left(-\dfrac{\mathrm dp}{\mathrm dx}\right)$ | $h$、$H$ 间隙 | 精确解；$Q\propto H^3$ | 13 §2 |
| F-76 | $u_*=\sqrt{\dfrac{\tau_w}{\rho}}=\bar v\sqrt{\dfrac{\lambda}{8}}$；$\dfrac{u}{u_*}=\dfrac1\kappa\ln\dfrac{yu_*}{\nu}+B$ | $\kappa\approx0.41$、$B\approx5$ | 对数律，适用于近壁对数区；管心与粘性底层需修正 | 13 §4.2 |
| F-77 | $\dfrac{u}{u_{max}}=\left(\dfrac{y}{R}\right)^{1/7}$，$\bar v=0.8167u_{max}$ | $y$ 自壁面量起 | 圆管湍流 $1/7$ 律，$10^4<Re<10^5$ 光滑管 | 13 §4.1 |
| F-78 | $c=\sqrt{\gamma RT}$；$\dfrac{T_0}{T}=1+\dfrac{\gamma-1}{2}Ma^2$；$\dfrac{p_0}{p}=\left(\dfrac{T_0}{T}\right)^{\frac{\gamma}{\gamma-1}}$ | $\gamma$ 比热比，$R$ 气体常数 | 理想气体一维等熵流动 | 14 §2–3 |
| F-79 | $\dfrac{T^*}{T_0}=\dfrac{2}{\gamma+1}$，$\dfrac{p^*}{p_0}=\left(\dfrac{2}{\gamma+1}\right)^{\frac{\gamma}{\gamma-1}}=0.5283$ | 上标 * 为 $Ma=1$ 状态 | 空气（$\gamma=1.4$）；壅塞判据 | 14 §4.1 |
| F-80 | $\dfrac{\mathrm dA}{A}=(Ma^2-1)\dfrac{\mathrm dv}{v}$ | $A$ 截面积 | 一维等熵；$Ma<1$ 收缩加速、$Ma>1$ 扩张加速 | 14 §4.2 |
| F-81 | $\dot m_{\max}=0.0404\dfrac{A^*p_0}{\sqrt{T_0}}$（空气，SI） | $A^*$ 喉部面积 | 壅塞后的最大流量；与背压无关 | 14 §5.2 |
| F-82 | $M_2^2=\dfrac{1+\frac{\gamma-1}{2}M_1^2}{\gamma M_1^2-\frac{\gamma-1}{2}}$，$\dfrac{p_2}{p_1}=1+\dfrac{2\gamma}{\gamma+1}(M_1^2-1)$，$\dfrac{\rho_2}{\rho_1}=\dfrac{(\gamma+1)M_1^2}{2+(\gamma-1)M_1^2}$ | 下标 1/2 为波前/波后 | 正激波；密度比上限 $\frac{\gamma+1}{\gamma-1}=6$ | 14 §6.3 |
| F-83 | $v=C_v\sqrt{2gH}$，$Q=C_dA\sqrt{2gH}$，$C_d=C_cC_v$ | $A$ 孔口面积 | 孔口/管嘴出流；取 $H$ 为孔心水头 | 15 §1–2 |
| F-84 | $t=\dfrac{2A_R}{C_da\sqrt{2g}}\left(\sqrt{H_1}-\sqrt{H_2}\right)$ | $A_R$ 容器截面，$a$ 孔口面积 | 等截面容器泄空；变截面需分段积分 | 15 §3 |
| F-85 | $\Delta p=\rho c\,\Delta v$；$c=\dfrac{c_0}{\sqrt{1+Kd/(Ee)}}$，$c_0=\sqrt{K/\rho}\approx1450$ m/s | $K$ 体积模量，$E$ 管材弹性模量，$e$ 壁厚 | 儒可夫斯基水击；$d/e$ 越大波速越低 | 15 §4.2–4.3 |
| F-86 | $t_r=\dfrac{2L}{c}$；$t_c\le t_r$ 取全压，$t_c>t_r$ 乘 $t_r/t_c$ | $L$ 管长，$t_c$ 关阀时间 | 相长与直接/间接水击判据 | 15 §4.4 |
| F-87 | $z_D=z_c+\dfrac{J_c}{z_cA}$；$F=\dfrac{P(z_D-z_h)}{l_F}$ | $J_c$ 对形心轴惯性矩，$z_h$ 铰点深度 | 压力中心与启闭力；力臂是竖直距离 | 16 §1 |
| F-88 | $\tan\theta=\dfrac ag$；$\Delta h=\dfrac {aL}{2g}$；$z=\dfrac{\omega^2r^2}{2g}$，$V_{\text{抛物面}}=\dfrac12\pi R^2h$ | $a$ 加速度，$\omega$ 角速度 | 相对静止；抛物面体积为外接圆柱的一半 | 16 §2 |
| F-89 | $r=\dfrac IV$，$GM=r+z_B-z_G$；圆柱 $r=\dfrac{D^2}{16T}$ | $I$ 水线面惯性矩，$V$ 排水体积，$T$ 吃水 | 浮体稳定判据；$GM>0$ 才稳 | 16 §3 |
| F-90 | $H_p=z+h_w$（两断面均取池面）或 $H_p=z+(h_w-h_{\text{exit}})+\dfrac{v^2}{2g}$ | $h_{\text{exit}}=\zeta_{\text{out}}v^2/2g$ | 两式恒等；重复计入是常见错 | 17 §2 |
| F-91 | $t=\dfrac{2V}{Q_0}$；$R=2\sin\dfrac\alpha2\,(p_1A+\rho Qv)$，$\theta=90^\circ-\dfrac\alpha2$ | $V$ 总容积，$\alpha$ 转角 | 泄空速算（精确）；等径无损弯管合力 | 17 §4–A2 |
| F-92 | $Q_{op}=\sqrt{\dfrac{H_0-z}{a+S}}$；变速 $H=k^2H_0-aQ^2$，$k=n/n_0$ | $H_0$ 关死点扬程，$a$ 曲线陡度 | 工作点与变速调节；有 $z$ 时 $Q$ 不按 $k$ 成比例 | 18 §1–2 |
| F-93 | $\mathrm{NPSH}_a=\dfrac{p_{\text{atm}}-p_v}{\rho g}-H_s-h_{f,s}$；$[H_s]=\dfrac{p_{\text{atm}}-p_v}{\rho g}-\mathrm{NPSH}_r-h_{f,s}-0.5$ | $H_s$ 吸上高度 | 汽蚀校核；判据 $\mathrm{NPSH}_a\ge\mathrm{NPSH}_r+0.5$ | 18 §3 |
| F-94 | $\Delta p=\Delta p_{\text{full}}\cdot\dfrac{2L}{c\,t_c}$；$t_c=\dfrac{\Delta p_{\text{full}}\,t_r}{\Delta p}$ | $t_r=2L/c$ | 水击压强与关阀时间成反比；减半需加倍 | 18 §4.2 |
| F-95 | $n_\pi=n-m$；$C_D=f(Re)$；$\dfrac{P}{\rho n^3D^5}=f\left(\dfrac{Q}{nD^3}\right)$ | $m$ 量纲矩阵秩 | π 定理；泵的无量纲特性 | 19 §1–2 |
| F-96 | $Fr$：$v_r=\sqrt\lambda$、$F_r=\rho_r\lambda^3$、$Q_r=\lambda^{5/2}$；$Re$：$v_r=\nu_r/\lambda$、$F_r=\rho_r\lambda^2v_r^2$ | $\lambda=L_m/L_p$ | 两套换算不能混用 | 19 §4 |
| F-97 | $\nu_m=\nu_p\lambda^{3/2}$；$C_f=\dfrac{0.075}{(\lg Re-2)^2}$（ITTC 1957） | — | Re–Fr 矛盾；船模摩擦系数 | 19 §5、§6 |
| F-98 | 圆柱：$v_\theta=-U(2\sin\theta+k)$，$C_p=1-(2\sin\theta+k)^2$，$L=\rho U\Gamma$ | $k=\Gamma/(2\pi Ua)$ | 有环量圆柱；压强积分与 $\rho U\Gamma$ 恒等 | 20 §2 |
| F-99 | $\delta_{lam}=5\sqrt{\dfrac{\nu x}{U}}$，$\delta_{turb}=\dfrac{0.37x}{Re_x^{0.2}}$；$C_f=\dfrac{0.074}{Re_L^{0.2}}-\dfrac{1700}{Re_L}$ | $x$ 自前缘量起 | 平板边界层；层流式不能延伸到转捩后 | 20 §3 |
| F-100 | $A^*=\dfrac{\dot m\sqrt{T_0}}{0.0404\,p_0}$（空气）；$\dfrac{A_e}{A^*}$ 由 $M_e$ 定 | 空气系数 0.0404 | 喷管设计的两个数 | 21 §1 |
| F-101 | $M_1^2=\dfrac{(p_2/p_1)(\gamma+1)+(\gamma-1)}{2\gamma}$ | 下标 1 为波前 | 由压比反解激波马赫数 | 21 §3 |
| F-102 | $\dfrac{4fL^*}{D}=\dfrac{1-M^2}{\gamma M^2}+\dfrac{\gamma+1}{2\gamma}\ln\dfrac{(\gamma+1)M^2}{2+(\gamma-1)M^2}$ | $f$ 范宁因子（$=\lambda/4$） | Fanno 流；超过 $4fL^*/D$ 则壅塞 | 21 §4 |
| F-103 | $v=\dfrac1nR^{2/3}J^{1/2}$；梯形 $A=h(b+mh)$、$\chi=b+2h\sqrt{1+m^2}$ | $R=A/\chi$ | 明渠均匀流；$n$ 为曼宁系数 | 22 §2 |
| F-104 | $h_c=\left(\dfrac{q^2}{g}\right)^{1/3}$，$E_{min}=1.5h_c$ | $q=Q/b$ | 临界水深与最小比能 | 22 §3 |
| F-105 | $\dfrac{h_2}{h_1}=\dfrac{\sqrt{1+8Fr_1^2}-1}{2}$；$h_f=\dfrac{(h_2-h_1)^3}{4h_1h_2}$ | 下标 1 为跃前 | 水跃共轭水深与能量损失 | 22 §4 |
| F-106 | $Q=mb\sqrt{2g}H^{3/2}$ | $H$ 堰上水头 | 堰流；薄壁堰 $m\approx0.42$ | 22 §5 |

## 量与单位速查

| 量 | 符号 | 单位 | 工程常见换算 |
|---|---|---|---|
| 压强 | $p$ | $\mathrm{Pa}$ | $1\ \mathrm{atm}=101.325\ \mathrm{kPa}=10.33\ \mathrm{mH_2O}=760\ \mathrm{mmHg}$；$1\ \mathrm{bar}=100\ \mathrm{kPa}$；$1\ \mathrm{at}=98.07\ \mathrm{kPa}$ |
| 动力粘度 | $\mu$ | $\mathrm{Pa\cdot s}$ | $1\ \mathrm{Pa\cdot s}=10\ \mathrm P=1000\ \mathrm{cP}$；水 $20^\circ\mathrm C$ 约 $1\ \mathrm{cP}$ |
| 运动粘度 | $\nu$ | $\mathrm{m^2/s}$ | $1\ \mathrm{m^2/s}=10^4\ \mathrm{St}=10^6\ \mathrm{cSt}$ |
| 表面张力 | $\sigma$ | $\mathrm{N/m}$ | 水 $20^\circ\mathrm C$ 约 $0.0728\ \mathrm{N/m}$ |
