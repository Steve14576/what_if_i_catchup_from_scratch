# 概率论与数理统计——附录：关键概念·公式·中英对照字典（AA）

> 定位：本课程的附录、字典——不必像正文循循善诱从头讲，但每条都**说清"是什么"**（完整、自足的定义，忘了翻回来能重新明白这东西到底指什么）；**只写"怎么用"不写"是什么"是禁止的**。首次出现的叙述性教学（动机/例子/推导）在对应讲正文里，本表不重复也不替代。
> 编号固定 `AA_`，不随讲次增加而重排。维护：每讲交付后补入本讲新条目；第 2 遍回查时批量对账去重（每条"首次出现讲次"与正文交叉核对）。
> 理解层次三档：**要能推导/手算** ／ **要知道有这回事+何时找它** ／ **要建立直觉**。

## 一、概念与术语（中英对照）

| 概念（中文） | 英文/缩写 | 定义（说清"是什么"） | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 随机现象 | random phenomenon | 结果事先无法确定的现象（掷骰子、抽签、测量噪声）；与"确定现象"相对 | 第 01 讲 | 要建立直觉 |
| 随机试验 | random experiment | 满足"可重复、结果不止一个、单次结果事先无法确定"的试验 | 第 01 讲 | 要知道有这回事 |
| 样本空间 | sample space, $\Omega$ | 一次随机试验所有可能结果构成的集合；是所有概率计算的"分母" | 第 01 讲 | 要能推导/手算 |
| 样本点 | sample point, $\omega$ | 样本空间里的单个结果 | 第 01 讲 | 要知道有这回事 |
| 事件 | event | 样本空间的一个子集，即"被某个问题打包的一堆结果"；事件 $A$ 发生 ⇔ 本次结果 $\omega\in A$ | 第 01 讲 | 要能推导/手算 |
| 基本事件 | elementary event | 只含一个样本点的事件 | 第 01 讲 | 要知道有这回事 |
| 必然事件 / 不可能事件 | certain / impossible event | 等于 $\Omega$ 的事件（概率 1）/ 等于 $\varnothing$ 的事件（概率 0） | 第 01 讲 | 要知道有这回事 |
| 事件并 | union, $A\cup B$ | "A 或 B 至少一个发生"的结果集合；口语"或"在此含"同时发生" | 第 01 讲 | 要能推导/手算 |
| 事件交 | intersection, $A\cap B$（简写 $AB$） | "A 且 B 同时发生"的结果集合；$P(AB)$ 是简写，不是除法 | 第 01 讲 | 要能推导/手算 |
| 事件补（对立） | complement, $\bar A=A^c$ | "A 不发生"的结果集合；与 A 互斥且合起来等于 $\Omega$ | 第 01 讲 | 要能推导/手算 |
| 事件差 | difference, $A-B$ | "A 发生而 B 不发生"的结果集合 | 第 01 讲 | 要知道有这回事 |
| 互斥 | mutually exclusive | 两个（或多个）事件交为空：$AB=\varnothing$，不可能同时发生；注意与"独立"（第 03 讲）方向相反 | 第 01 讲 | 要能推导/手算 |
| 频率 | frequency | 试验 $n$ 次中事件发生次数 ÷ $n$；会波动，但随 $n$ 增大波动范围收窄、贴向概率 | 第 01 讲 | 要建立直觉 |
| 频率稳定性 | statistical regularity | 频率"波动收窄、趋近某个固定值"的经验现象；是大数定律（第 14 讲）的经验基础 | 第 01 讲 | 要建立直觉 |
| 概率（公理化） | probability, $P(\cdot)$ | 给事件派一个数的规则，满足三公理：非负、归一（$P(\Omega)=1$）、可加（互斥事件相加） | 第 01 讲 | 要能推导/手算 |
| 古典概型 | classical probability model | 样本空间有限且每个结果等可能时，$P(A)=|A|/|\Omega|$（有利个数/总个数） | 第 01 讲 | 要能推导/手算 |
| 等可能 | equally likely | 每个样本点概率相同；来源是物理对称或公平规则，不能保证时不得使用 | 第 01 讲 | 要建立直觉 |
| 几何概型 | geometric probability model | 样本空间为可度量区域且均匀随机时，$P(A)=A$ 的度量（长度/面积/体积）÷ $\Omega$ 的度量 | 第 01 讲 | 要能推导/手算 |
| 均匀随机的 | uniformly random | 几何版的"等可能"：每个等面积的子区域得到相等概率 | 第 01 讲 | 要建立直觉 |
| 蒙特卡洛方法 | Monte Carlo method | 用大量随机样本的统计量（频率/均值）去估计想算的量；本课作为验证手段贯穿各讲，不设独立讲 | 第 01 讲 | 要建立直觉 |
| 加法原理 | addition principle | 完成一件事有若干类**互不相容**的办法，总办法数 = 各类办法数之和（分类计数） | 第 02 讲 | 要能推导/手算 |
| 乘法原理 | multiplication principle | 完成一件事需依次经过 $k$ 步，各步选择数相乘（分步计数）；每步选择数不依赖前面具体选了什么 | 第 02 讲 | 要能推导/手算 |
| 阶乘 | factorial, $n!$ | $n\times(n-1)\times\cdots\times1$；规定 $0!=1$ | 第 02 讲 | 要会用 |
| 排列数 | arrangements, $A_n^k$ | 从 $n$ 个不同元素中**有序**取 $k$ 个（不放回）的排法数，$=n(n-1)\cdots(n-k+1)=n!/(n-k)!$ | 第 02 讲 | 要能推导/手算 |
| 全排列 | full permutation | $A_n^n=n!$，把 $n$ 个元素全部排列 | 第 02 讲 | 要会用 |
| 组合数 | combinations, $C_n^k=\binom{n}{k}$ | 从 $n$ 个不同元素中**无序**取 $k$ 个的组数，$=A_n^k/k!=n!/(k!(n-k)!)$；也读作"n 选 k" | 第 02 讲 | 要能推导/手算 |
| 组合对称性 | $C_n^k=C_n^{n-k}$ | 挑 $k$ 个留下，等价于淘汰 $n-k$ 个，组数相同 | 第 02 讲 | 要会用 |
| 放回 / 不放回 | with / without replacement | 取出后是否放回去；决定同一元素能否被重复取到，是计数题必先辨明的一维 | 第 02 讲 | 要建立直觉 |
| 隔板法 | stars and bars | 把 $k$ 个**相同**物体分给 $n$ 个对象（允许空）的方案数 $=C_{n+k-1}^k$，即方程 $x_1+\cdots+x_n=k$ 的非负整数解数 | 第 02 讲 | 要能推导/手算 |
| 补集计数 | complementary counting | 数"至少一个"时改数补集"一个都没有"，用总数减掉 | 第 02 讲 | 要会用 |
| 分组去重 | grouping | 把 $n$ 个不同元素分成若干**无编号**的堆，需除以堆数的阶乘；分给有区别的对象则不用除 | 第 02 讲 | 要会用 |
| 有重复元素的排列 | permutation with repetition | $n$ 个元素中含重复（同类各 $n_1,n_2,\dots$ 个）时，排列数 $=n!/(n_1!n_2!\cdots)$ | 第 02 讲 | 要会用 |
| 条件概率 | conditional probability, $P(B\mid A)$ | 在 A 发生的条件下 B 发生的概率，$=P(AB)/P(A)$（$P(A)>0$）；等价于把样本空间缩到 A 再归一 | 第 03 讲 | 要能推导/手算 |
| 乘法公式 | multiplication rule | $P(AB)=P(A)P(B\mid A)=P(B)P(A\mid B)$；多事件链式 $P(ABC)=P(A)P(B\mid A)P(C\mid AB)$ | 第 03 讲 | 要能推导/手算 |
| 相互独立 | mutually independent | 两事件满足 $P(AB)=P(A)P(B)$；含义是"一个发生不改变另一个的概率" | 第 03 讲 | 要能推导/手算 |
| 两两独立 | pairwise independent | 任意两个都满足乘积式；**不等于**相互独立（掷两枚硬币反例：$P(ABC)=0\ne1/8$） | 第 03 讲 | 要能推导/手算 |
| 划分 / 完备事件组 | partition | 一组事件两两互斥、并起来是整个 $\Omega$、每个概率大于 0 | 第 03 讲 | 要会用 |
| 先验概率 | prior probability | $P(B_i)$：看到结果前对起因 $B_i$ 的相信程度 | 第 03 讲 | 要建立直觉 |
| 似然 | likelihood | $P(A\mid B_i)$：若起因是 $B_i$，观察到结果 $A$ 的可能有多大 | 第 03 讲 | 要建立直觉 |
| 后验概率 | posterior probability | $P(B_i\mid A)$：看到结果 $A$ 后更新的相信程度 | 第 03 讲 | 要建立直觉 |
| 基础比率谬误 | base rate fallacy | 忽略先验（基础比率）、只看检测准确率，导致把阳性者患病率估得过高 | 第 03 讲 | 要建立直觉 |
| 随机变量 | random variable, $X$ | 定义在样本空间上的实值函数 $X:\Omega\to\mathbb R$，给每个试验结果贴一个数 | 第 04 讲 | 要建立直觉 |
| 离散型随机变量 | discrete random variable | 取值是有限个或可数无穷个孤立点的随机变量 | 第 04 讲 | 要建立直觉 |
| 连续型随机变量 | continuous random variable | 取值铺满一个区间的随机变量 | 第 04 讲 | 要建立直觉 |
| 分布律 / 概率质量函数 | probability mass function, PMF | 离散型的取值概率列表 $P(X=x_k)=p_k$；满足 $p_k\ge 0$ 且 $\sum_k p_k=1$ | 第 04 讲 | 要能推导/手算 |
| 分布函数 / 累积分布函数 | cumulative distribution function, CDF | $F(x)=P(X\le x)$，对一切实数有定义；统一离散与连续 | 第 04 讲 | 要能推导/手算 |
| 概率密度函数 | probability density function, PDF | 连续型的密度 $f$：$F(x)=\int_{-\infty}^{x}f(t)\,dt$，$f\ge 0$、$\int_{-\infty}^{\infty}f=1$；**不是概率**，可大于 1 | 第 04 讲 | 要能推导/手算 |
| 0-1 分布 / 伯努利分布 | Bernoulli distribution | 一次试验只取 0/1：$P(1)=p$、$P(0)=1-p$；后面分布的基本零件 | 第 05 讲 | 要会用 |
| 二项分布 | binomial distribution, $B(n,p)$ | $n$ 次独立重复试验中成功次数；$P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}$ | 第 05 讲 | 要能推导/手算 |
| 泊松分布 | Poisson distribution, $P(\lambda)$ | 固定时间/面积里稀有事件发生次数；$P(X=k)=\frac{\lambda^k}{k!}e^{-\lambda}$；是二项的稀有事件极限 | 第 05 讲 | 要能推导/手算 |
| 几何分布 | geometric distribution, $G(p)$ | 首次成功所需的试验次数；$P(X=k)=(1-p)^{k-1}p$；具无记忆性 | 第 05 讲 | 要能推导/手算 |
| 超几何分布 | hypergeometric distribution | 有限总体不放回抽取的成功数；$P(X=k)=\frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}$ | 第 05 讲 | 要能推导/手算 |
| 无记忆性 | memoryless property | $P(X>m+n\mid X>m)=P(X>n)$；几何分布与指数分布具有 | 第 05 讲 | 要建立直觉 |
| 稀有事件近似 | Poisson approximation | $n$ 大、$p$ 小、$np=\lambda$ 固定时二项分布 $\approx$ 泊松分布 | 第 05 讲 | 要会用 |
| 均匀分布 | uniform distribution, $U(a,b)$ | 在区间 $[a,b]$ 上等可能取值；密度 $f=1/(b-a)$（$a<x<b$），分布函数 $F=(x-a)/(b-a)$ | 第 06 讲 | 要能推导/手算 |
| 指数分布 | exponential distribution, $\mathrm{Exp}(\lambda)$ | 描述等待时间；密度 $f=\lambda e^{-\lambda x}$（$x>0$），分布函数 $F=1-e^{-\lambda x}$，尾概率 $e^{-\lambda t}$；具无记忆性 | 第 06 讲 | 要能推导/手算 |
| 速率参数 | rate parameter, $\lambda$ | 指数分布中单位时间内事件发生的速率，量纲为 1/时间；$\lambda$ 越大等待越短 | 第 06 讲 | 要建立直觉 |
| 正态分布 / 高斯分布 | normal (Gaussian) distribution, $N(\mu,\sigma^2)$ | 密度为 $\frac{1}{\sqrt{2\pi}\sigma}e^{-(x-\mu)^2/(2\sigma^2)}$ 的连续分布；$\mu$ 是位置参数（中心），$\sigma$ 是尺度参数（$\sigma^2$ 为方差）；定义域为整条实轴 | 第 07 讲 | 要能推导/手算 |
| 标准正态分布 | standard normal distribution, $N(0,1)$ | $\mu=0$、$\sigma=1$ 的正态分布；任何正态标准化后都化为它 | 第 07 讲 | 要能推导/手算 |
| 标准化 | standardization, $Z=\frac{X-\mu}{\sigma}$ | 把 $X\sim N(\mu,\sigma^2)$ 变成 $Z\sim N(0,1)$ 的平移+缩放变换；只换坐标，不改变概率 | 第 07 讲 | 要能推导/手算 |
| 标准正态分布函数 | $\Phi(z)$ | $\Phi(z)=P(Z\le z)=\frac{1}{\sqrt{2\pi}}\int_{-\infty}^{z}e^{-t^2/2}\,\mathrm{d}t$；无初等函数表达式，只能查表或数值计算 | 第 07 讲 | 要能推导/手算（查表） |
| $3\sigma$ 法则 | three-sigma rule | 正态下 $P(\lvert X-\mu\rvert<k\sigma)=2\Phi(k)-1$；$k=1,2,3$ 分别给 $0.6827/0.9545/0.9973$；**仅正态（或极接近正态）成立** | 第 07 讲 | 要建立直觉 |
| 分位点 | quantile | 满足 $P(X\le x_q)=q$ 的那个 $x_q$；描述分布被切掉多少面积处的取值 | 第 07 讲 | 要会用 |
| 厚尾 | heavy tail | 极端值出现频率显著高于正态的分布特征；此时用正态建模会严重低估极端事件概率 | 第 07 讲 | 要建立直觉 |
| 中心极限定理 | central limit theorem, CLT | 大量相互独立、同分布的随机变量之和经标准化后，分布趋近 $N(0,1)$；是正态普遍性的来源 | 第 07 讲（预告）、第 14 讲（正式） | 要知道有这回事 |
| 随机变量函数的分布 | distribution of $g(X)$ | 已知 $X$ 的分布时，新随机变量 $Y=g(X)$ 的分布；不能直接把 $g^{-1}(y)$ 代入 $f_X$ 得到 | 第 08 讲 | 要能推导/手算 |
| 分布函数法 | CDF method | 先求 $F_Y(y)=P(g(X)\le y)$（解不等式化到 $X$），再对 $y$ 求导得密度的通法；适用于任意 $g$ | 第 08 讲 | 要能推导/手算 |
| 公式法 / 变量变换法 | transformation (change-of-variable) method | $g$ 严格单调可导时直接用 $f_Y(y)=f_X(h(y))\lvert h'(y)\rvert$，$h$ 是 $g$ 的反函数 | 第 08 讲 | 要能推导/手算 |
| 雅可比（一维） | Jacobian (1-D) | 反函数导数的绝对值 $\lvert h'(y)\rvert$，含义是"$Y$ 走一个单位时 $X$ 走多少个单位"（宽度缩放比的倒数）；二维时为行列式（第 10 讲） | 第 08 讲 | 要会用 |
| 支（分支） | branch | 非单调 $g$ 在每一段单调区间上的反函数分支；每个 $y$ 的水平线与图像的交点数就是支数 | 第 08 讲 | 要建立直觉 |
| 卡方分布 | chi-square distribution, $\chi^2(k)$ | $k$ 个相互独立的标准正态变量的平方和所服从的分布；$k=1$ 时密度为 $\frac{1}{\sqrt{2\pi y}}e^{-y/2}$（$y>0$） | 第 08 讲（预告）、第 15 讲（正式） | 要知道有这回事 |
| 二维随机变量 | bivariate random vector, $(X,Y)$ | 在同一次试验中同时取值的两个随机变量；它们由联合分布共同描述，而不是两个一维分布拼在一起 | 第 09 讲 | 要建立直觉 |
| 联合分布函数 | joint CDF, $F(x,y)$ | $F(x,y)=P(X\le x,\ Y\le y)$，两个条件同时成立（事件交）；对一切实数对定义 | 第 09 讲 | 要能推导/手算 |
| 联合分布律 | joint PMF, $p_{ij}$ | 离散型的 $p_{ij}=P(X=x_i,Y=y_j)$；满足 $p_{ij}\ge0$ 且双求和为 1 | 第 09 讲 | 要能推导/手算 |
| 联合密度 | joint PDF, $f(x,y)$ | 连续型的密度；区域概率为二重积分，且 $f\ge0$、全平面二重积分为 1 | 第 09 讲 | 要能推导/手算 |
| 支撑 | support | $f(x,y)>0$（离散为 $p_{ij}>0$）的区域，即"概率可能落在哪儿"；其形状携带变量间是否牵制的信息 | 第 09 讲 | 要建立直觉 |
| 边缘分布 | marginal distribution | 单个变量的分布，由联合把另一个变量加掉（离散）或积掉（连续）得到；是联合的"压扁" | 第 09 讲 | 要能推导/手算 |
| 边缘化 | marginalization | 由联合求边缘的操作：$p_{i\cdot}=\sum_j p_{ij}$ 或 $f_X(x)=\int f(x,y)\,dy$ | 第 09 讲 | 要能推导/手算 |
| 条件分布 | conditional distribution | 固定一个变量后另一个变量的分布；离散为 $p_{ij}/p_{i\cdot}$，连续为 $f(x,y)/f_X(x)$ | 第 09 讲 | 要能推导/手算 |
| 条件密度 | conditional density, $f_{Y\mid X}(y\mid x)$ | $f(x,y)/f_X(x)$（$f_X(x)>0$）；固定 $x$ 后作为 $y$ 的密度，对 $y$ 积分为 1 | 第 09 讲 | 要能推导/手算 |
| 二维独立 | independence of two variables | 对一切 $x,y$ 有 $F(x,y)=F_X(x)F_Y(y)$；离散等价于 $p_{ij}=p_{i\cdot}p_{\cdot j}$，连续等价于 $f=f_Xf_Y$ | 第 09 讲 | 要能推导/手算 |
| 笛卡尔积支撑 | Cartesian-product support | 形如 $A\times B$ 的支撑（$X$ 与 $Y$ 的取值范围互不牵制）；非此形状可快速否决独立（需支撑内部密度为正） | 第 09 讲 | 要建立直觉 |
| 卷积 | convolution | 两密度的运算 $(f_X*f_Y)(z)=\int f_X(x)f_Y(z-x)\,\mathrm{d}x$；含义是独立随机变量之和的密度 | 第 10 讲 | 要能推导/手算 |
| 极值分布 | distribution of extremes | $M=\max(X,Y)$ 与 $N=\min(X,Y)$ 的分布；通过 $F_M(z)=F(z,z)$、$F_N(z)=1-P(X>z,Y>z)$ 表述 | 第 10 讲 | 要能推导/手算 |
| 雅可比行列式 | Jacobian determinant | 二维可逆变换的偏导矩阵的行列式 $\partial(x,y)/\partial(u,v)$；绝对值为面积元的缩放倍数 | 第 10 讲 | 要能推导/手算 |
| 可逆变换 | invertible transformation | 在支撑上一一对应、连续可微、雅可比不为 0 的变量代换；不满足时需按支合并或换方法 | 第 10 讲 | 要能推导/手算 |
| 加法的封闭性 | closure under addition | 某分布族的独立随机变量之和仍属同族的性质；正态、泊松、二项（同 $p$）封闭，均匀、指数不封闭 | 第 10 讲 | 要建立直觉 |
| 数学期望 | mathematical expectation, $E[X]$ | 按概率加权的平均：离散为 $\sum x_kp_k$，连续为 $\int xf(x)\mathrm{d}x$；存在的前提是绝对可积 | 第 11 讲 | 要能推导/手算 |
| 众数 | mode | 使概率（离散）或密度（连续）取最大值的点；与期望不是同一个概念 | 第 11 讲 | 要建立直觉 |
| 绝对可积 | absolute integrability | $\sum\lvert x_k\rvert p_k<\infty$ 或 $\int\lvert x\rvert f<\infty$；不满足时期望无定义，不能靠对称抵消 | 第 11 讲 | 要能推导/手算 |
| LOTUS | law of the unconscious statistician | $E[g(X)]$ 直接用 $g$ 与 $X$ 的分布计算（求和或积分），不必先求 $g(X)$ 的分布 | 第 11 讲 | 要能推导/手算 |
| 期望的线性性 | linearity of expectation | $E[aX+bY]=aE[X]+bE[Y]$，对任意 $X,Y$ 成立，不要求独立（只要期望存在） | 第 11 讲 | 要能推导/手算 |
| 指示变量 | indicator variable, $\mathbf 1_A$ | 事件 $A$ 发生时取 1、否则取 0 的随机变量；$E[\mathbf 1_A]=P(A)$ | 第 11 讲 | 要能推导/手算 |
| 方差 | variance, $\mathrm{Var}(X)$ | $E[(X-\mu)^2]$，偏离均值的平方的期望；衡量分散程度，单位为原变量单位的平方 | 第 12 讲 | 要能推导/手算 |
| 标准差 | standard deviation, $\sigma$ | $\sqrt{\mathrm{Var}(X)}$，与 $X$ 同单位；报告波动时通常用 $\sigma$ 而不是方差 | 第 12 讲 | 要能推导/手算 |
| 协方差 | covariance, $\mathrm{Cov}(X,Y)$ | $E[(X-\mu_X)(Y-\mu_Y)]$，两个变量同向/反向偏离的加权度量；由它引出相关系数 | 第 12 讲（预告）、第 13 讲（正式） | 要能推导/手算 |
| 原点矩 / 中心矩 | raw / central moment | $\alpha_k=E[X^k]$ 与 $\mu_k=E[(X-\mu)^k]$；一阶原点矩是期望，二阶中心矩是方差 | 第 12 讲 | 要知道有这回事 |
| 偏度 | skewness, $\gamma_1$ | $\mu_3/\sigma^3$；衡量左右不对称，对称分布为 0，右尾长为正 | 第 12 讲 | 要知道有这回事 |
| 峰度 | kurtosis, $\gamma_2$ | $\mu_4/\sigma^4$；正态为 3，大于 3 表示尾部更厚（超额峰度为 $\gamma_2-3$） | 第 12 讲 | 要知道有这回事 |
| 马尔可夫不等式 | Markov's inequality | 非负变量 $Y$ 满足 $P(Y\ge a)\le E[Y]/a$（$a>0$） | 第 12 讲 | 要能推导/手算 |
| 切比雪夫不等式 | Chebyshev's inequality | $P(\lvert X-\mu\rvert\ge k\sigma)\le1/k^2$，即内侧概率 $\ge1-1/k^2$；不依赖分布形状，但很保守 | 第 12 讲 | 要能推导/手算 |
| 相关系数 | correlation coefficient, $\rho$ | $\mathrm{Cov}(X,Y)/(\sigma_X\sigma_Y)$；去掉量纲的线性关联度量，取值在 $[-1,1]$，$\lvert\rho\rvert=1$ 当且仅当几乎必然线性 | 第 13 讲 | 要能推导/手算 |
| 不相关 | uncorrelated | $\rho=0$（等价于 $\mathrm{Cov}=0$）；只排除线性趋势，不排除非线性依赖 | 第 13 讲 | 要能推导/手算 |
| 柯西-施瓦茨不等式 | Cauchy-Schwarz inequality | $\lvert E[UV]\rvert^2\le E[U^2]E[V^2]$；取 $U=X-\mu_X$、$V=Y-\mu_Y$ 就得到 $\lvert\rho\rvert\le1$ | 第 13 讲 | 要能推导/手算 |
| 二维正态分布 | bivariate normal distribution | 联合密度由 $\mu_X,\mu_Y,\sigma_X,\sigma_Y$ 与相关系数 $\rho$ 完全确定；边缘都是一维正态；$\rho=0$ 时密度分解 | 第 13 讲 | 要能推导/手算 |
| 协方差矩阵 | covariance matrix, $\Sigma$ | $\begin{pmatrix}\mathrm{Var}X&\mathrm{Cov}(X,Y)\\\mathrm{Cov}(X,Y)&\mathrm{Var}Y\end{pmatrix}$；正定等价于两个方差为正且 $\lvert\rho\rvert<1$ | 第 13 讲 | 要知道有这回事 |
| 样本均值 | sample mean, $\bar X$ | $\bar X=(X_1+\cdots+X_n)/n$；期望 $\mu$、方差 $\sigma^2/n$，标准差 $\sigma/\sqrt n$ | 第 14 讲 | 要能推导/手算 |
| 依概率收敛 | convergence in probability | 对任意 $\varepsilon>0$，$P(\lvert Y_n-c\rvert\ge\varepsilon)\to0$；与普通极限的区别是"偏离概率趋于 0" | 第 14 讲 | 要能推导/手算 |
| 弱大数定律 | weak law of large numbers | 独立同分布且方差有限时 $\bar X_n\xrightarrow{P}\mu$；切比雪夫版由 $\sigma^2/(n\varepsilon^2)$ 给出界 | 第 14 讲 | 要能推导/手算 |
| 中心极限定理 | central limit theorem, CLT | 独立同分布、$0<\sigma^2<\infty$ 时 $(S_n-n\mu)/(\sigma\sqrt n)\xrightarrow{d}N(0,1)$ | 第 14 讲 | 要能推导/手算 |
| 连续性修正 | continuity correction | 离散变量用连续分布近似时，将 $P(X\le k)$ 对应到 $k+0.5$；可显著降低误差 | 第 14 讲 | 要会用 |
| 总体 | population | 研究对象的全体，数学上就是一个分布或它的参数（如 $N(\mu,\sigma^2)$） | 第 15 讲 | 要建立直觉 |
| 样本 | sample, $X_1,\dots,X_n$ | 与总体同分布、相互独立的随机变量；抽样前是随机变量，抽样后得到样本值 | 第 15 讲 | 要能推导/手算 |
| 统计量 | statistic | 样本的函数，且**不含未知参数**；如 $\bar X$、$S^2$、$\max X_i$ | 第 15 讲 | 要能推导/手算 |
| 抽样分布 | sampling distribution | 统计量作为随机变量的分布；区间估计与检验的基础 | 第 15 讲 | 要能推导/手算 |
| 自由度 | degrees of freedom | 平方和中能自由变动的项数；$S^2$ 的自由度是 $n-1$，因为偏差满足 $\sum D_i=0$ | 第 15 讲 | 要能推导/手算 |
| 卡方分布 | chi-square distribution, $\chi^2(k)$ | $k$ 个独立标准正态的平方和；均值 $k$、方差 $2k$；右偏，$k$ 大时趋对称 | 第 15 讲 | 要能推导/手算 |
| t 分布 | Student's t-distribution, $t(k)$ | $Z/\sqrt{U/k}$，$Z\sim N(0,1)$ 与 $U\sim\chi^2(k)$ 独立；对称、尾部比正态厚 | 第 15 讲 | 要能推导/手算 |
| F 分布 | F-distribution, $F(d_1,d_2)$ | $(U/d_1)/(V/d_2)$，两卡方独立；只取正值、右偏；用于方差比与方差分析 | 第 15 讲 | 要能推导/手算 |
| 点估计 | point estimation | 用样本构造统计量去估计未知参数；给出一个具体数值而非区间（区间估计在 18 讲） | 第 16 讲 | 要能推导/手算 |
| 估计量 | estimator, $\hat\theta$ | 用于估计参数的统计量（随机变量）；抽样前有抽样分布 | 第 16 讲 | 要能推导/手算 |
| 估计值 | estimate | 抽样后代入具体样本算出的数 | 第 16 讲 | 要能推导/手算 |
| 矩估计 | method of moments, MOM | 令样本矩等于总体矩，解出参数；几个参数列几个方程 | 第 16 讲 | 要能推导/手算 |
| 似然函数 | likelihood function, $L(\theta)$ | 固定样本值、把联合密度（或分布律）看成参数 $\theta$ 的函数；越大表示该参数下样本越可能出现 | 第 16 讲 | 要能推导/手算 |
| 对数似然 | log-likelihood, $\ell(\theta)$ | $\ln L(\theta)$；连乘变连加，最大值位置不变 | 第 16 讲 | 要能推导/手算 |
| 极大似然估计 | maximum likelihood estimate, MLE | 使 $L(\theta)$（或 $\ell(\theta)$）最大的参数值；可能在边界，不能只靠求导 | 第 16 讲 | 要能推导/手算 |
| 不变性 | invariance of MLE | 若 $\hat\theta$ 是 $\theta$ 的 MLE，则 $g(\hat\theta)$ 是 $g(\theta)$ 的 MLE（$g$ 一一） | 第 16 讲 | 要会用 |
| 无偏估计 | unbiased estimator | 对每个 $\theta$ 都有 $E[\hat\theta]=\theta$；只约束平均位置，不约束波动 | 第 17 讲 | 要能推导/手算 |
| 偏差 | bias | $\mathrm{Bias}(\hat\theta)=E[\hat\theta]-\theta$；有偏估计可能有更小的 MSE | 第 17 讲 | 要能推导/手算 |
| 有效性 | efficiency | 两个无偏估计中方差更小者更有效；相对效率是方差之比 | 第 17 讲 | 要能推导/手算 |
| 一致估计 | consistent estimator | $\hat\theta_n\xrightarrow{P}\theta$；偏差与方差都趋于 0 是充分条件 | 第 17 讲 | 要能推导/手算 |
| 均方误差 | mean squared error, MSE | $E[(\hat\theta-\theta)^2]=\mathrm{Var}(\hat\theta)+[\mathrm{Bias}(\hat\theta)]^2$ | 第 17 讲 | 要能推导/手算 |
| 最小方差无偏估计 | UMVUE | 在某个模型下所有无偏估计中方差最小者；本课只点名，不展开构造方法 | 第 17 讲 | 要知道有这回事 |
| 置信区间 | confidence interval | 由样本构造的随机区间 $[L,U]$，满足 $P(L\le\theta\le U)=1-\alpha$；抽样后得到一个具体区间 | 第 18 讲 | 要能推导/手算 |
| 置信水平 | confidence level, $1-\alpha$ | 重复抽样下区间覆盖真值的长期频率；不是参数落在当前区间的概率 | 第 18 讲 | 要能推导/手算 |
| 枢轴量 | pivotal quantity | 含参数、但分布不依赖任何未知参数的样本函数；分位点可查表 | 第 18 讲 | 要能推导/手算 |
| 标准误 | standard error, SE | 统计量的标准差；均值的情形是 $\sigma/\sqrt n$，$\sigma$ 未知时用 $S/\sqrt n$ | 第 18 讲 | 要能推导/手算 |
| 合并方差 | pooled variance, $S_p^2$ | 两组正态样本在等方差假设下的加权平均方差，自由度 $n_1+n_2-2$ | 第 18 讲 | 要会用 |
| 原假设 | null hypothesis, $H_0$ | 检验的默认立场，通常是"参数等于某值"或"无差异"；只有数据足够极端才拒绝它 | 第 19 讲 | 要能推导/手算 |
| 备择假设 | alternative hypothesis, $H_1$ | $H_0$ 的对立面，通常是研究者想证明的方向；决定单侧还是双侧 | 第 19 讲 | 要能推导/手算 |
| 显著性水平 | significance level, $\alpha$ | 事先定的第一类错误率上限；$H_0$ 为真时错误拒绝它的概率不超过 $\alpha$ | 第 19 讲 | 要能推导/手算 |
| 检验统计量 | test statistic | 在 $H_0$ 下分布已知的统计量；观测值超出临界值则落入拒绝域 | 第 19 讲 | 要能推导/手算 |
| 拒绝域 | rejection region | 使 $H_0$ 被拒绝的统计量取值集合；由 $\alpha$ 与单双侧确定 | 第 19 讲 | 要能推导/手算 |
| 第一类错误 | Type I error | $H_0$ 为真却被拒绝（弃真），概率上限为 $\alpha$ | 第 19 讲 | 要能推导/手算 |
| 第二类错误 | Type II error | $H_0$ 为假却未被拒绝（取伪），概率为 $\beta$，依赖具体备择值 | 第 19 讲 | 要能推导/手算 |
| 功效 | power, $1-\beta$ | $H_0$ 为假时正确拒绝的概率；随效应、$n$、$\alpha$ 增大而升高 | 第 19 讲 | 要能推导/手算 |
| p 值 | p-value | 在 $H_0$ 成立下，得到当前或更极端结果的概率；不是 $H_0$ 为真的概率 | 第 19 讲 | 要能推导/手算 |
| 检验与区间对偶 | duality | 双侧 $\alpha$ 检验不拒绝 $\theta_0$ $\iff$ $\theta_0$ 落在 $1-\alpha$ 置信区间内 | 第 19 讲 | 要能推导/手算 |
| 多重比较 | multiple comparisons | 同时做 $m$ 次检验时假阳性累积；族错误率 $1-(1-\alpha)^m$ | 第 19 讲 | 要会用 |
| Bonferroni 校正 | Bonferroni correction | 将每次检验门槛改为 $\alpha/m$，使族错误率不超过 $\alpha$；代价是功效下降 | 第 19 讲 | 要会用 |
| 拟合优度检验 | goodness-of-fit test | 检验一组观测频数是否符合某个理论分布或比例；统计量 $\sum(O-E)^2/E$ | 第 20 讲 | 要能推导/手算 |
| 列联表 | contingency table | 两个分类变量的 $r\times c$ 交叉频数表；独立性检验的基础 | 第 20 讲 | 要能推导/手算 |
| 期望频数 | expected frequency, $E$ | 拟合优度里由理论比例算出的频数；列联表里 $E_{ij}=R_iC_j/n$ | 第 20 讲 | 要能推导/手算 |
| Yates 校正 | Yates' continuity correction | $2\times2$ 表小样本时把偏差绝对值减 $0.5$ 再平方，使检验更保守 | 第 20 讲 | 要知道有这回事 |
| Fisher 精确检验 | Fisher's exact test | 不依赖卡方近似的 $2\times2$ 精确检验；期望频数太小时使用 | 第 20 讲 | 要知道有这回事 |
| 单因素方差分析 | one-way ANOVA | 检验 $k$ 组均值是否全部相等；把总平方和拆成组间与组内，用 $F=\mathrm{MSA}/\mathrm{MSE}$ 检验 | 第 21 讲 | 要能推导/手算 |
| 组间平方和 | between-group SS, SSA | $\sum_i n_i(\bar y_i-\bar y_{\cdot\cdot})^2$；度量组均值离总均值的距离 | 第 21 讲 | 要能推导/手算 |
| 组内平方和 | within-group SS, SSE | $\sum_{ij}(y_{ij}-\bar y_i)^2$；度量每组内部的波动，合并后方差就是 $\mathrm{MSE}$ | 第 21 讲 | 要能推导/手算 |
| 均方 | mean square, MS | 平方和除以自由度；$\mathrm{MSA}=\mathrm{SSA}/(k-1)$，$\mathrm{MSE}=\mathrm{SSE}/(N-k)$ | 第 21 讲 | 要能推导/手算 |
| 方差齐性 | homogeneity of variance | 各组总体方差相等；方差分析的前提之一，不满足时用 Welch ANOVA 或变换 | 第 21 讲 | 要会用 |
| Tukey HSD | Tukey's honestly significant difference | 等样本量下所有两两比较的事后方法；均值差超过 HSD 则显著 | 第 21 讲 | 要会用 |
| 效应量 $\eta^2$ | eta squared | $\mathrm{SSA}/\mathrm{SST}$，组间变异占总变异的比例 | 第 21 讲 | 要能推导/手算 |
| 一元线性回归 | simple linear regression | 模型 $y_i=\beta_0+\beta_1x_i+\varepsilon_i$；描述一个自变量与因变量的线性关系 | 第 22 讲 | 要能推导/手算 |
| 最小二乘 | ordinary least squares, OLS | 选择 $\beta_0,\beta_1$ 使残差平方和 $\sum(y_i-\beta_0-\beta_1x_i)^2$ 最小 | 第 22 讲 | 要能推导/手算 |
| 正规方程 | normal equations | 最小二乘的一阶条件：$\sum e_i=0$、$\sum x_ie_i=0$ | 第 22 讲 | 要能推导/手算 |
| 残差 | residual, $e_i$ | $e_i=y_i-\hat y_i$；是误差项 $\varepsilon_i$ 的样本估计，不是误差项本身 | 第 22 讲 | 要能推导/手算 |
| 决定系数 | coefficient of determination, $R^2$ | $\mathrm{SSR}/\mathrm{SST}$，因变量总变异中被线性回归解释的比例 | 第 22 讲 | 要能推导/手算 |
| 残差标准误 | residual standard error, $s$ | $\sqrt{\mathrm{SSE}/(n-2)}$，估计 $\sigma$ | 第 22 讲 | 要能推导/手算 |
| 预测区间 | prediction interval, PI | 给定 $x_0$ 时，对"一个新观测"的区间；比均值 CI 宽，根号内多一个 $1$ | 第 22 讲 | 要能推导/手算 |
| 外推 | extrapolation | 在数据范围之外使用回归模型；线性关系无法由数据验证，不确定性迅速增大 | 第 22 讲 | 要会用 |
| 交叉熵 | cross-entropy | 分类问题中负对数似然的形式；二分类为 $-\sum[y\ln p+(1-y)\ln(1-p)]$ | 第 23 讲 | 要知道有这回事 |
| 正则化 | regularization | 在损失后加惩罚项（L2 为 $\lambda\sum\beta_j^2$）；对应贝叶斯先验，用于控制偏差-方差权衡 | 第 23 讲 | 要会用 |
| 遗漏变量偏误 | omitted variable bias | 漏掉与 $x$ 相关的变量 $z$ 时，$\operatorname{plim}\hat\beta_1=\beta_1+\beta_2\mathrm{Cov}(x,z)/\mathrm{Var}(x)$ | 第 23 讲 | 要能推导/手算 |
| 因果识别设计 | identification designs | 随机实验、工具变量、双重差分、断点回归；靠设计而非回归本身获得因果解释 | 第 23 讲 | 要知道有这回事 |
| 伪回归 | spurious regression | 两条独立非平稳序列做回归，常得到高 $R^2$ 与显著 $t$；经典检验失效 | 第 23 讲 | 要能推导/手算 |
| AR(1) | first-order autoregression | $X_t=\phi X_{t-1}+\varepsilon_t$，$\lvert\phi\rvert<1$；平稳方差 $\sigma^2/(1-\phi^2)$，自相关 $\phi^k$ | 第 23 讲 | 要能推导/手算 |
| 样本比例失衡 | sample ratio mismatch, SRM | A/B 中两组样本比例与设计不符；先查埋点/分流，不应继续分析 | 第 23 讲 | 要会用 |

## 二、关键公式

| 公式 | 符号与记法各指什么 | 适用条件 | 出处 |
|---|---|---|---|
| $0\le P(A)\le 1$ | $P$ 给任何事件 $A$ 派的数 | 一切概率（公理 1 + 对立推得） | 第 01 讲 §3.3 |
| $P(\bar A)=1-P(A)$ | $\bar A$=A 的对立事件 | 一切事件 | 第 01 讲 §3.3 |
| $P(\varnothing)=0$ | $\varnothing$=空集（不可能事件） | 一切概率模型 | 第 01 讲 §3.3 |
| $A\subset B \Rightarrow P(A)\le P(B)$ | 集合包含关系 | 一切事件对 | 第 01 讲 §3.3 |
| $P(A\cup B)=P(A)+P(B)-P(AB)$ | $\cup$=并（至少一个），$AB$=交（同时）；减号去掉被数两次的重叠 | 一切事件对（$A,B$ 互斥时 $P(AB)=0$ 退化为公理 3） | 第 01 讲 §3.3 |
| $P(A\cup B\cup C)=\sum P - \sum P(AB) + P(ABC)$ | 三事件容斥：加单个、减两两、加三三 | 一切三元事件组 | 第 01 讲 §3.3 |
| $P(A)=\dfrac{|A|}{|\Omega|}$ | $|A|$=事件含结果个数，$|\Omega|$=样本空间总个数 | 古典概型：有限 + 等可能 | 第 01 讲 §4 |
| $P(A)=\dfrac{\mathrm{度量}(A)}{\mathrm{度量}(\Omega)}$ | 度量=长度/面积/体积 | 几何概型：可度量区域 + 均匀随机 | 第 01 讲 §5 |
| $f_n(A)=\dfrac{n_A}{n}$ | $n$=试验次数，$n_A$=A 发生的次数 | 频率的定义，$n$ 大时贴向 $P(A)$ | 第 01 讲 §3.1 |
| $A_n^k=n(n-1)\cdots(n-k+1)=\dfrac{n!}{(n-k)!}$ | $n$=元素总数，$k$=取出个数 | 有序、不放回 | 第 02 讲 §2 |
| $C_n^k=\dfrac{A_n^k}{k!}=\dfrac{n!}{k!(n-k)!}$ | 同上；分母 $k!$ 除掉同一组内 $k!$ 种重复顺序 | 无序、不放回 | 第 02 讲 §3 |
| $C_n^k=C_n^{n-k}$ | 组合对称性 | 一切 $0\le k\le n$ | 第 02 讲 §3.3 |
| $n^k$ | $n$=每次可选项数，$k$=取几次 | 有序、放回 | 第 02 讲 §4 |
| $C_{n+k-1}^{k}$ | 隔板法/无序放回 | 分 $k$ 个相同物体给 $n$ 个对象（可空） | 第 02 讲 §4.3 |
| $\dfrac{n!}{n_1!\,n_2!\cdots}$ | $n_i$=第 $i$ 类重复元素的个数 | 有重复元素的全排列 | 第 02 讲 §5.3 |
| $P(B\mid A)=\dfrac{P(AB)}{P(A)}$ | 条件概率定义 | $P(A)>0$ | 第 03 讲 §1 |
| $P(AB)=P(A)P(B\mid A)=P(B)P(A\mid B)$ | 乘法公式 | $P(A),P(B)>0$ | 第 03 讲 §2 |
| $P(ABC)=P(A)P(B\mid A)P(C\mid AB)$ | 链式乘法 | 各条件概率有意义 | 第 03 讲 §2.2 |
| $P(AB)=P(A)P(B)$ | 独立定义 | 两事件 | 第 03 讲 §3.1 |
| $P(A)=\sum_i P(B_i)P(A\mid B_i)$ | 全概率公式 | $\{B_i\}$ 是划分 | 第 03 讲 §4 |
| $P(B_i\mid A)=\dfrac{P(B_i)P(A\mid B_i)}{\sum_j P(B_j)P(A\mid B_j)}$ | 贝叶斯公式 | $\{B_i\}$ 是划分且 $P(A)>0$ | 第 03 讲 §5 |
| $F(x)=P(X\le x)$ | 分布函数定义 | 一切随机变量（离散/连续/混合） | 第 04 讲 §3 |
| $P(a<X\le b)=F(b)-F(a)$ | 区间概率 | 一切随机变量 | 第 04 讲 §3.3 |
| $F(x)=\sum_{x_k\le x}p_k$ | 离散型 CDF=分布律累加 | 离散型 | 第 04 讲 §5 |
| $F(x)=\int_{-\infty}^{x}f(t)\,dt$ | 连续型 CDF=密度积分 | 连续型 | 第 04 讲 §4.2 |
| $P(X=k)=\binom{n}{k}p^{k}(1-p)^{n-k}$ | 二项分布分布律 | $n$ 次独立重复、每次成功率 $p$ | 第 05 讲 §2.1 |
| $P(X=k)=\frac{\lambda^{k}}{k!}e^{-\lambda}$ | 泊松分布分布律 | 稀有事件计数，$\lambda$ 为平均次数 | 第 05 讲 §3.1 |
| $P(X=k)=(1-p)^{k-1}p$ | 几何分布分布律（$k\ge1$） | 数到首次成功（试验次数口径） | 第 05 讲 §4.1 |
| $P(X=k)=\frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}$ | 超几何分布分布律 | 有限总体 $N$，成功类 $K$，抽 $n$ 不放回 | 第 05 讲 §5.1 |
| $f(x)=\dfrac{1}{b-a}$（$a<x<b$） | 均匀分布密度 | 其余处为 0 | 第 06 讲 §2.2 |
| $F(x)=\dfrac{x-a}{b-a}$（$a\le x\le b$） | 均匀分布分布函数 | $x<a$ 为 0，$x>b$ 为 1 | 第 06 讲 §2.2 |
| $f(x)=\lambda e^{-\lambda x}$（$x>0$） | 指数分布密度 | $x\le0$ 时为 0 | 第 06 讲 §3.2 |
| $F(x)=1-e^{-\lambda x}$（$x\ge0$） | 指数分布分布函数 | $x<0$ 时为 0 | 第 06 讲 §3.2 |
| $P(X>t)=e^{-\lambda t}$ | 指数分布尾概率 | $t\ge0$ | 第 06 讲 §3.2 |
| $P(X>s+t\mid X>s)=P(X>t)$ | 无记忆性 | 指数分布（连续）、几何分布（离散） | 第 06 讲 §3.6 |
| $f(x)=\dfrac{1}{\sqrt{2\pi}\,\sigma}e^{-\frac{(x-\mu)^2}{2\sigma^2}}$ | $\mu$=位置参数，$\sigma$=尺度参数（$\sigma>0$） | 正态分布，$x\in\mathbb R$ | 第 07 讲 §1.1 |
| $\int_{-\infty}^{\infty}e^{-\frac{(x-\mu)^2}{2\sigma^2}}\,\mathrm{d}x=\sigma\sqrt{2\pi}$ | 高斯积分（平移缩放形式） | $\sigma>0$ | 第 07 讲 §1.3（BB.4） |
| $Z=\dfrac{X-\mu}{\sigma}\sim N(0,1)$ | 标准化 | $X\sim N(\mu,\sigma^2)$，$\sigma>0$ | 第 07 讲 §3.1 |
| $P(X\le c)=\Phi\left(\dfrac{c-\mu}{\sigma}\right)$ | 正态分布函数化为标准正态 | $X\sim N(\mu,\sigma^2)$ | 第 07 讲 §4.2 |
| $\Phi(-z)=1-\Phi(z)$ | 标准正态对称性 | 任意实数 $z$ | 第 07 讲 §4.2 |
| $P(a<X<b)=\Phi\left(\frac{b-\mu}{\sigma}\right)-\Phi\left(\frac{a-\mu}{\sigma}\right)$ | 正态区间概率 | $X\sim N(\mu,\sigma^2)$，$a<b$ | 第 07 讲 §4.2 |
| $P(\lvert X-\mu\rvert<k\sigma)=2\Phi(k)-1$ | $3\sigma$ 法则的一般式 | 正态，$k>0$ | 第 07 讲 §5.1 |
| $aX+b\sim N(a\mu+b,\ a^2\sigma^2)$ | 正态的线性变换 | $X\sim N(\mu,\sigma^2)$，$a\ne0$ | 第 07 讲 §6.1 |
| $\displaystyle\sum_{i=1}^{n}a_iX_i\sim N\left(\sum_{i=1}^{n}a_i\mu_i,\ \sum_{i=1}^{n}a_i^2\sigma_i^2\right)$ | 正态的线性组合 | 各 $X_i$ 相互独立且 $X_i\sim N(\mu_i,\sigma_i^2)$ | 第 07 讲 §6.2 |
| $F_Y(y)=P\bigl(g(X)\le y\bigr)$ | 分布函数法第一步；再解不等式、求导 | 任意 $g$ | 第 08 讲 §2.1 |
| $f_Y(y)=f_X\bigl(h(y)\bigr)\,\lvert h'(y)\rvert$ | $h=g^{-1}$；$\lvert h'\rvert$ 为宽度缩放比 | $g$ 严格单调、可导、$g'\ne0$ | 第 08 讲 §3.2 |
| $f_Y(y)=\displaystyle\sum_{i=1}^{k}f_X\bigl(h_i(y)\bigr)\,\lvert h_i'(y)\rvert$ | 分段单调时逐支相加 | 每段严格单调可导 | 第 08 讲 §4.2 |
| $f_Y(y)=\dfrac{1}{2\sqrt{y}}$（$0<y<1$） | $Y=X^2$，$X\sim U(0,1)$（对 $U(-1,1)$ 也成立） | $0<y<1$，其余为 0 | 第 08 讲 §2.2 / §2.3 |
| $f_Y(y)=\dfrac{1}{\sqrt{2\pi y}}e^{-y/2}$（$y>0$） | $Y=X^2$，$X\sim N(0,1)$，即 $\chi^2(1)$ | $y>0$，其余为 0 | 第 08 讲 §4.1 |
| $f_Y(y)=2\varphi(y)$（$y>0$） | $Y=\lvert X\rvert$，$X\sim N(0,1)$；$\varphi$ 为标准正态密度 | $y>0$，其余为 0 | 第 08 讲 §4.4 |
| $F(x,y)=\int_{-\infty}^{x}\int_{-\infty}^{y}f(u,v)\,\mathrm{d}v\,\mathrm{d}u$ | $u,v$ 为积分哑变量 | 连续型联合密度 | 第 09 讲 §1 |
| $p_{i\cdot}=\sum_j p_{ij}$，$f_X(x)=\int f(x,y)\,\mathrm{d}y$ | 边缘化（另一变量加掉/积掉） | 离散 / 连续 | 第 09 讲 §3.1 |
| $f_{Y\mid X}(y\mid x)=\dfrac{f(x,y)}{f_X(x)}$ | 条件密度；固定 $x$，对 $y$ 归一 | $f_X(x)>0$ | 第 09 讲 §5.1 |
| $f(x,y)=f_X(x)f_Y(y)$ | 二维独立判据（需对一切点成立） | 连续型；离散对应 $p_{ij}=p_{i\cdot}p_{\cdot j}$ | 第 09 讲 §6.1 |
| $f_X(x)=2x$，$f_Y(y)=2(1-y)$ | 三角形 $\{0\le y\le x\le1\}$ 上均匀（$f=2$）的边缘密度 | $0<x<1$、$0<y<1$ | 第 09 讲 §3.3 |
| $f_a(x,y)=1+a(2x-1)(2y-1)$ | 边缘恒为 $U(0,1)$ 的族；$a=0$ 独立，$a\ne0$ 不独立 | $0\le x,y\le1$，$\lvert a\rvert\le1$ | 第 09 讲 §4.1 |
| $f_Z(z)=\int_{-\infty}^{\infty}f(x,z-x)\,\mathrm{d}x$ | $f$ 为 $(X,Y)$ 的联合密度；$x$ 为哑变量 | 有联合密度（不要求独立） | 第 10 讲 §2.1 |
| $f_Z(z)=\int_{-\infty}^{\infty}f_X(x)f_Y(z-x)\,\mathrm{d}x$ | 卷积公式 | $X,Y$ 独立 | 第 10 讲 §2.1 |
| $f_Z(z)=z\ (0<z<1),\ 2-z\ (1\le z<2)$ | 两个独立 $U(0,1)$ 之和的密度 | 仅两个同分布均匀变量 | 第 10 讲 §2.2 |
| $f_Z(z)=\lambda^2 z e^{-\lambda z}\ (z>0)$ | 两个独立 $\mathrm{Exp}(\lambda)$ 之和，即 $\mathrm{Gamma}(2,\lambda)$ | 同速率、相互独立 | 第 10 讲 §2.3 |
| $F_{\max}(z)=F(z,z)$；独立时 $=F_X(z)F_Y(z)$ | 最大值分布 | 一般 / 独立两种口径 | 第 10 讲 §3.1 |
| $F_{\min}(z)=1-P(X>z,Y>z)$；独立时 $=1-(1-F_X)(1-F_Y)$ | 最小值分布 | 一般 / 独立两种口径 | 第 10 讲 §3.1 |
| $f_{\max}=nF^{n-1}f$，$f_{\min}=n(1-F)^{n-1}f$ | $n$ 个独立同分布变量的极值密度 | 共同 $F,f$ | 第 10 讲 §3.3 |
| $f_{U,V}(u,v)=f_{X,Y}(x(u,v),y(u,v))\,\lvert J\rvert$ | $J=\partial(x,y)/\partial(u,v)$，面积缩放比 | 一一对应、可微、$J\ne0$ | 第 10 讲 §4.1 |
| $E[X]=\sum_k x_kp_k$ | 离散型；$x_k$ 为取值，$p_k$ 为对应概率 | $\sum\lvert x_k\rvert p_k<\infty$ | 第 11 讲 §1.1 |
| $E[X]=\int_{-\infty}^{\infty}xf(x)\,\mathrm{d}x$ | 连续型；$f$ 为密度 | $\int\lvert x\rvert f<\infty$ | 第 11 讲 §1.1 |
| $E[g(X)]=\sum_k g(x_k)p_k$ 或 $\int g(x)f(x)\mathrm{d}x$ | LOTUS | 期望存在 | 第 11 讲 §3.1 |
| $E[aX+bY]=aE[X]+bE[Y]$ | 线性性，**无条件** | 各项期望存在 | 第 11 讲 §4.1 |
| $E[XY]=E[X]E[Y]$ | 乘积期望 | 需独立（或其一为常数） | 第 11 讲 §5.1 |
| $E[\mathbf 1_A]=P(A)$ | 指示变量的期望等于事件概率 | 任意事件 $A$ | 第 11 讲 §3.6 |
| $E[X]=np$（二项）、$\lambda$（泊松）、$1/p$（几何）、$1/\lambda$（指数）、$(a+b)/2$（均匀） | 常见分布的期望汇总 | 参数如各分布定义 | 第 11 讲 §2 |
| $\mathrm{Var}(X)=E[(X-\mu)^2]=E[X^2]-\mu^2$ | 方差定义与简化公式 | 二阶矩存在 | 第 12 讲 §1–§2 |
| $\mathrm{Var}(aX+b)=a^2\mathrm{Var}(X)$ | 线性变换 | $a,b$ 为常数 | 第 12 讲 §3.1 |
| $\mathrm{Var}(X+Y)=\mathrm{Var}X+\mathrm{Var}Y+2\mathrm{Cov}(X,Y)$ | 和的方差 | 方差与协方差存在 | 第 12 讲 §3.2 |
| $P(Y\ge a)\le E[Y]/a$ | 马尔可夫不等式 | $Y\ge0$，$a>0$ | 第 12 讲 §5.1 |
| $P(\lvert X-\mu\rvert\ge k\sigma)\le1/k^2$ | 切比雪夫不等式 | $k>0$，方差存在 | 第 12 讲 §5.2 |
| $\gamma_1=\mu_3/\sigma^3$，$\gamma_2=\mu_4/\sigma^4$ | 偏度与峰度 | 三、四阶中心矩存在 | 第 12 讲 §4.9 |
| $\mathrm{Cov}(X,Y)=E[(X-\mu_X)(Y-\mu_Y)]=E[XY]-E[X]E[Y]$ | 协方差定义与简化公式 | 二阶矩存在 | 第 13 讲 §1 |
| $\mathrm{Cov}(aX+b,\ cY+d)=ac\,\mathrm{Cov}(X,Y)$ | 协方差的双线性 | $a,b,c,d$ 为常数 | 第 13 讲 §1.3 |
| $\rho=\dfrac{\mathrm{Cov}(X,Y)}{\sigma_X\sigma_Y}$ | 相关系数 | $\sigma_X,\sigma_Y>0$ | 第 13 讲 §2.1 |
| $\lvert\rho\rvert\le1$ | 相关系数的取值范围 | 方差存在且为正 | 第 13 讲 §2.2 |
| $\lvert\rho\rvert=1\iff Y=aX+b$（$a\ne0$）几乎必然 | 相关系数取极值的含义 | 同上 | 第 13 讲 §2.3 |
| $\mathrm{Cov}(X+Y,\ X-Y)=\mathrm{Var}(X)-\mathrm{Var}(Y)$ | 和与差的协方差 | 方差存在 | 第 13 讲 §1.3 习题 |
| $\mathrm{Cov}(X,Y)=0\iff\rho=0$ | 不相关的定义 | 方差存在且为正 | 第 13 讲 §3.1 |
| $E[\bar X]=\mu$，$\mathrm{Var}(\bar X)=\sigma^2/n$ | 样本均值的中心与波动 | 独立同分布、方差存在 | 第 14 讲 §1.2 |
| $P(\lvert\bar X-\mu\rvert\ge\varepsilon)\le\sigma^2/(n\varepsilon^2)$ | 弱大数定律的切比雪夫界 | 同上，$\varepsilon>0$ | 第 14 讲 §2.2 |
| $\dfrac{S_n-n\mu}{\sigma\sqrt n}\xrightarrow{d}N(0,1)$ | 中心极限定理（标准形式） | 独立同分布，$0<\sigma^2<\infty$ | 第 14 讲 §3.2 |
| $B(n,p)\approx N(np,np(1-p))$，$P(X\le k)\approx\Phi\left(\dfrac{k+0.5-np}{\sqrt{np(1-p)}}\right)$ | 二项的正态近似（含连续性修正） | $n$ 较大、$p$ 不接近 0 或 1 | 第 14 讲 §3.4 |
| $S^2=\dfrac{1}{n-1}\sum_{i=1}^{n}(X_i-\bar X)^2$ | 样本方差；分母 $n-1$ 对应当自由度 | 来自正态总体时 $(n-1)S^2/\sigma^2\sim\chi^2(n-1)$ | 第 15 讲 §1.4 |
| $f(x)=\dfrac{1}{2^{k/2}\Gamma(k/2)}x^{k/2-1}e^{-x/2}$（$x>0$） | $\chi^2(k)$ 的密度 | $k$ 为正整数 | 第 15 讲 §2.2 |
| $T=\dfrac{Z}{\sqrt{U/k}}\sim t(k)$ | $t$ 分布的构造 | $Z\sim N(0,1)$、$U\sim\chi^2(k)$ 且独立 | 第 15 讲 §3.1 |
| $F=\dfrac{U/d_1}{V/d_2}\sim F(d_1,d_2)$；$E[F]=\dfrac{d_2}{d_2-2}$（$d_2>2$） | $F$ 的构造与均值 | $U,V$ 独立卡方 | 第 15 讲 §4.1–§4.2 |
| $F_{d_1,d_2}(1-\alpha)=1/F_{d_2,d_1}(\alpha)$ | 查表用的倒数恒等式 | 同上 | 第 15 讲 §4.3 |
| $\bar X\sim N(\mu,\sigma^2/n)$；$\dfrac{(n-1)S^2}{\sigma^2}\sim\chi^2(n-1)$；$\bar X\perp S^2$；$\dfrac{\bar X-\mu}{S/\sqrt n}\sim t(n-1)$ | 正态总体四定理 | 样本来自 $N(\mu,\sigma^2)$ | 第 15 讲 §5.1 |
| $L(\theta)=\prod_{i=1}^{n}f(x_i;\theta)$ 或 $\prod P(X=x_i;\theta)$ | 似然函数 | 样本值固定，看参数 | 第 16 讲 §3.1 |
| $\ell(\theta)=\sum_{i=1}^{n}\ln f(x_i;\theta)$ | 对数似然 | 同上 | 第 16 讲 §3.2 |
| $\hat p=k/n$（二项）、$\hat\lambda=\bar x$（泊松）、$\hat\lambda=1/\bar x$（指数） | 常见分布的闭式 MLE | 样本独立同分布 | 第 16 讲 §3.3–§3.5 |
| $\hat\mu=\bar x$，$\hat\sigma^2=\frac1n\sum(x_i-\bar x)^2$ | 正态的 MLE（与矩估计一致） | 两参数均未知 | 第 16 讲 §3.6 |
| $\hat\theta_{\text{MLE}}=\max x_i$（$U(0,\theta)$） | 均匀分布的 MLE（边界解） | 样本均在 $[0,\theta]$ 内 | 第 16 讲 §3.7 |
| $\hat\theta_{\text{MOM}}=2\bar x$（$U(0,\theta)$） | 均匀分布的矩估计 | 可能小于 $\max x_i$，不可行 | 第 16 讲 §2.5 |
| $\mathrm{Bias}(\hat\theta)=E[\hat\theta]-\theta$ | 偏差定义 | 期望存在 | 第 17 讲 §1.1 |
| $E[S^2]=\sigma^2$；$E[\hat\sigma^2_{\text{MLE}}]=\frac{n-1}{n}\sigma^2$ | 正态方差两种估计的期望 | 样本独立同分布、方差存在 | 第 17 讲 §1.3–§1.4 |
| $E[\max X_i]=\frac{n}{n+1}\theta$（$U(0,\theta)$） | 最大值期望与 MLE 偏差 | 样本来自 $U(0,\theta)$ | 第 17 讲 §1.5 |
| $\mathrm{MSE}(\hat\theta)=\mathrm{Var}(\hat\theta)+[\mathrm{Bias}(\hat\theta)]^2$ | MSE 分解 | 二阶矩存在 | 第 17 讲 §4.1 |
| $\mathrm{MSE}_{\text{MLE}}=\frac{2\theta^2}{(n+1)(n+2)}$；$\mathrm{MSE}_{\text{MOM}}=\frac{\theta^2}{3n}$ | 均匀分布两法的 MSE | $U(0,\theta)$ | 第 17 讲 §4.2 |
| $\bar x\pm z_{1-\alpha/2}\dfrac{\sigma}{\sqrt n}$ | 均值区间（$\sigma$ 已知） | 正态或大样本 | 第 18 讲 §3.1 |
| $\bar x\pm t_{1-\alpha/2}(n-1)\dfrac{S}{\sqrt n}$ | 均值区间（$\sigma$ 未知） | 正态总体 | 第 18 讲 §3.2 |
| $\left[\dfrac{(n-1)S^2}{\chi^2_{1-\alpha/2}(n-1)},\dfrac{(n-1)S^2}{\chi^2_{\alpha/2}(n-1)}\right]$ | 方差区间 | 正态总体；上下限的分位点要反过来除 | 第 18 讲 §4.2 |
| $n\ge\left(\dfrac{z_{1-\alpha/2}\sigma}{E}\right)^2$ | 样本量（给定半宽 $E$） | 双侧 $z$ 区间 | 第 18 讲 §3.7 |
| $(\bar x_1-\bar x_2)\pm t_{1-\alpha/2}(n_1+n_2-2)S_p\sqrt{\frac1{n_1}+\frac1{n_2}}$ | 两均值差区间 | 两独立正态、等方差 | 第 18 讲 §5.1 |
| $\left[\dfrac{S_1^2/S_2^2}{F_{1-\alpha/2}},\dfrac{S_1^2/S_2^2}{F_{\alpha/2}}\right]$ | 两方差比区间 | 两独立正态 | 第 18 讲 §5.3 |
| $z=\dfrac{\bar x-\mu_0}{\sigma/\sqrt n}$；$t=\dfrac{\bar x-\mu_0}{S/\sqrt n}$ | 单均值 $z/t$ 检验 | $H_0$ 下分别服从 $N(0,1)$、$t(n-1)$ | 第 19 讲 §4.1–§4.2 |
| $\chi^2=\dfrac{(n-1)S^2}{\sigma_0^2}$ | 方差检验 | $H_0$ 下服从 $\chi^2(n-1)$；正态总体 | 第 19 讲 §4.3 |
| $t=\dfrac{\bar x_1-\bar x_2}{S_p\sqrt{1/n_1+1/n_2}}$ | 两均值差检验 | $H_0$ 下服从 $t(n_1+n_2-2)$；等方差 | 第 19 讲 §4.4 |
| $n\ge\left(\dfrac{(z_{1-\alpha}+z_{1-\beta})\sigma}{\Delta}\right)^2$ | 检验样本量（单侧） | 给定功效 $1-\beta$ 与效应 $\Delta$ | 第 19 讲 §2.4 |
| $1-(1-\alpha)^m$ | $m$ 次独立检验的族错误率 | $H_0$ 全真、检验独立 | 第 19 讲 §5.2 |
| $\chi^2=\sum_{i=1}^{k}\dfrac{(O_i-E_i)^2}{E_i}$ | 拟合优度统计量 | $H_0$ 下近似 $\chi^2(k-1)$；估 $m$ 个参数则 $k-1-m$ | 第 20 讲 §1.2–§1.6 |
| $E_{ij}=\dfrac{R_iC_j}{n}$ | 列联表期望频数 | 独立性假设下 | 第 20 讲 §2.2 |
| $\chi^2=\sum_{ij}\dfrac{(O_{ij}-E_{ij})^2}{E_{ij}}$ | 列联表独立性统计量 | $H_0$ 下近似 $\chi^2((r-1)(c-1))$ | 第 20 讲 §2.3 |
| $\chi^2_{\text{Yates}}=\sum\dfrac{(\lvert O-E\rvert-0.5)^2}{E}$ | Yates 校正统计量 | $2\times2$ 表、小样本 | 第 20 讲 §2.7 |
| $\mathrm{SST}=\mathrm{SSA}+\mathrm{SSE}$；$(N-1)=(k-1)+(N-k)$ | 平方和分解与自由度 | 单因素方差分析 | 第 21 讲 §2.3–§2.4 |
| $F=\dfrac{\mathrm{SSA}/(k-1)}{\mathrm{SSE}/(N-k)}$ | 方差分析的 $F$ 统计量 | $H_0$ 下 $\sim F(k-1,N-k)$ | 第 21 讲 §3.2 |
| $\mathrm{HSD}=q_{1-\alpha}(k,N-k)\sqrt{\mathrm{MSE}/n}$ | Tukey HSD | 等样本量、所有两两比较 | 第 21 讲 §5.2 |
| $\eta^2=\mathrm{SSA}/\mathrm{SST}$ | 效应量 | 单因素方差分析 | 第 21 讲 §5.4 |
| $\hat\beta_1=\dfrac{S_{xy}}{S_{xx}}$；$\hat\beta_0=\bar y-\hat\beta_1\bar x$ | 一元回归的最小二乘估计 | $S_{xx}=\sum(x_i-\bar x)^2$，$S_{xy}=\sum(x_i-\bar x)(y_i-\bar y)$ | 第 22 讲 §2.3 |
| $\mathrm{SST}=\mathrm{SSR}+\mathrm{SSE}$；$R^2=\mathrm{SSR}/\mathrm{SST}$ | 回归的方差分解与拟合优度 | $\mathrm{SSR}$ 自由度 $1$，$\mathrm{SSE}$ 自由度 $n-2$ | 第 22 讲 §3.1–§3.2 |
| $s=\sqrt{\mathrm{SSE}/(n-2)}$；$\mathrm{SE}(\hat\beta_1)=s/\sqrt{S_{xx}}$ | 残差标准误与斜率标准误 | 一元回归 | 第 22 讲 §4.1 |
| $t=\hat\beta_1/\mathrm{SE}(\hat\beta_1)\sim t(n-2)$ | 斜率检验 | $H_0:\beta_1=0$ | 第 22 讲 §4.2 |
| $\hat y_0\pm t\,s\sqrt{\frac1n+\frac{(x_0-\bar x)^2}{S_{xx}}}$ | 均值响应置信区间 | 给定 $x_0$ | 第 22 讲 §4.5 |
| $\hat y_0\pm t\,s\sqrt{1+\frac1n+\frac{(x_0-\bar x)^2}{S_{xx}}}$ | 新观测的预测区间 | 比均值 CI 多一个 $1$ | 第 22 讲 §4.5 |
| $-2\ln L=\text{常数}+\mathrm{SSE}/\sigma^2$（高斯噪声） | OLS 与 MLE 的等价 | 误差独立同分布、正态 | 第 23 讲 §2.2 |
| $\lambda=\sigma^2/\tau^2$ | L2 正则与高斯先验的对应 | 先验 $\beta\sim N(0,\tau^2)$ | 第 23 讲 §2.3 |
| $\mathrm{MSE}(\hat y_0)=\sigma^2+\mathrm{Bias}^2+\mathrm{Var}$ | 预测误差分解 | 新观测、模型固定 | 第 23 讲 §2.4 |
| $\operatorname{plim}\hat\beta_1=\beta_1+\beta_2\dfrac{\mathrm{Cov}(x,z)}{\mathrm{Var}(x)}$ | 遗漏变量偏误 | 真实模型含 $z$，但只回归 $x$ | 第 23 讲 §3.2 |
| $n\approx\dfrac{(z_{1-\alpha/2}+z_{1-\beta})^2[p_1(1-p_1)+p_2(1-p_2)]}{(p_1-p_2)^2}$ | 两比例检验的每组样本量 | 双侧、独立样本 | 第 23 讲 §4.2 |
| $\mathrm{Var}(X)=\dfrac{\sigma^2}{1-\phi^2}$；$\mathrm{Corr}(X_t,X_{t+k})=\phi^k$ | AR(1) 的平稳方差与自相关 | $\lvert\phi\rvert<1$ | 第 23 讲 §5.1 |
| $p(1-p)$（0-1）、$np(1-p)$（二项）、$\lambda$（泊松）、$(1-p)/p^2$（几何）、$(b-a)^2/12$（均匀）、$1/\lambda^2$（指数）、$\sigma^2$（正态） | 常见分布的方差汇总 | 参数如各分布定义 | 第 12 讲 §4 |