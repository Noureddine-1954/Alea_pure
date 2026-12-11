# Possible errors spotted on the course slides (for the human formula check)

The transcription in `corpus/clean/` stays faithful to the slides; these points are only flagged.

- ch1-s33: $\mathcal{A}_9^4$ is written $9\times8\times7\times6\times5 = 15120$; $\mathcal{A}_9^4 = 9\times8\times7\times6 = 3024$.
- ch1-s34: $\mathcal{A}_{26}^{10}$ is written 190275022309680000; the exact value is 19275223968000.
- ch1-s57: the numerator of $C_{49}^6$ lists 7 factors (48 twice); the result 13983816 is correct.
- ch2-s8: the slide says "A ⊂ B : dans tout les cas où B est réalisé A est aussi réalisé" (direction reversed); transcription gives the correct direction and quotes the slide.
- ch2-s18 (3): $P(A\setminus B) = P(A) - P(B)$ holds only when $B \subset A$ (in general $P(A) - P(A\cap B)$).
- ch3-s13: measurability is written $X^{-1}(B) \in \Omega$; it should be $X^{-1}(B) \in \mathcal{T}$.
- ch4-s45: $E(XY)$ is written with $P(X=k)P(Y=l)$; it should use the joint $P(X=k, Y=l)$ (the numbers 1/4 + 2/6 = 7/12 are the joint ones).
- ch5-s21: $P(X\ge2) = 1 - 3e^{-2} \approx 0.594$ (slide: 0.595, from rounding $3e^{-2} \approx 0.405$).
- ch5-s23: the slide prints "0.9738" for $0.97^{38}$ (exponent lost); transcription writes $0.97^{38}$.
- ch5-s34: $C_{50}^6 C_{950}^4 / C_{1000}^{10} \approx 2.03\times10^{-6}$, not $2.3\times10^{-3}$.
- ch5-s35: Poisson row reads $e^{\lambda}\lambda^k/k!$ (should be $e^{-\lambda}$); hypergeometric support reads $\min(\ ,M)$ (should be $\min(n,M)$); the uniform row gives mean/variance for $\{1,\dots,n\}$ only.
- ch6-s23: the slide stops at $\frac16-\frac19$; the value is $\frac1{18}$.
- ch6-s26: the covariance matrix has nonnegative eigenvalues. An eigenvalue can be zero, for example when $Y=X$.
- ch6-s38: "Le paramètre α" should read λ.
- ch6-s39 and ch6-s53: $\Gamma(a)$ is written $\int_0^\infty x^{a-1}e^{-\lambda x}dx$; the Gamma function is $\int_0^\infty x^{a-1}e^{-x}dx$.
- ch6-s48: "$\mathcal N(6,2)$" is standardised with $\sigma = 2$, i.e. read as $\mathcal N(m,\sigma)$, while the course notation is $\mathcal N(m,\sigma^2)$.
- ch6-s50: 99.8% for $m\pm3\sigma$ (usual value 99.7%).
- ch6-s53: the χ² density has $\exp[-\frac n2]$; it should be $\exp[-\frac x2]$.
- ch6-s55: moments heading names $X\sim\mathcal N(m,\sigma^2)$ instead of $X\sim\chi^2(n)$.
- ch6-s58: moments heading names $X_2\sim\chi^2(n)$ instead of $X\sim\mathcal T(n)$; $\operatorname{Var} = n/(n-2)$ holds for $n>2$.
- ch6-s71: χ²(n) itself does not converge to $\mathcal N(0,1)$; $(\chi^2_n - n)/\sqrt{2n}$ does.
