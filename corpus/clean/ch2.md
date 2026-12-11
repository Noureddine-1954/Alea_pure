# Chapitre 2 : Notions de Probabilités

## [ch2-s1] Cours de Probabilités

**Chapitre 2 : Notions de Probabilités**

Pr. Imane EL MALKI, Ecole Nationale des Sciences Appliquées de Khouribga.

## [ch2-s2] Objectifs du chapitre

But de la théorie des probabilités : développer un formalisme adapté à l'étude des phénomènes dans lequel le hasard intervient.

"aléatoire" vient de "alea" signifiant "jeu de dés" en latin.

Dans ce chapitre :

1. Langage de probabilités
2. Tribus
3. Espace probabiliste
4. Définition et propriétés d'une Probabilité

## [ch2-s3] Plan du chapitre

1. Langage de Probabilités
   - Vocabulaire des probabilités
   - Tribus
   - Espace probabilisable
2. Notions de Probabilités
   - Définition et propriétés d'une Probabilité
   - Équiprobabilité
   - Indépendance
   - Probabilités conditionnelles
   - Formule de Bayes

## [ch2-s4] Vocabulaire des probabilités

**Définition (Expérience aléatoire)**

Une expérience aléatoire est une épreuve que l'on peut répéter plusieurs fois et telle que :

- l'ensemble des résultats possibles est connu ;
- on ne peut pas prévoir, par avance, lequel de ces résultats sera réalisé.

**Définition (Univers)**

L'ensemble de tous les résultats possibles d'une expérience aléatoire constitue l'espace fondamental ou univers ou encore l'espace des observables ; on le note habituellement $\Omega$.

## [ch2-s5] Vocabulaire des probabilités

**Exemple :**

Jeter un dé et relever le nombre qui est sur sa face supérieure.
$$\Omega = \{1, 2, 3, 4, 5, 6\}$$

## [ch2-s6] Vocabulaire des probabilités

**Définition (Evénement)**

- Les sous-ensembles de l'univers $\Omega$ sont appelés événements.
- On distingue deux types d'événements :
  1. les événements simples ou événements élémentaires qui sont constitués d'un seul élément (autrement dit, un singleton) ;
  2. les événements composés.

**Remarque**

- Si $A$ est un évènement, alors $A$ appartient à $\mathcal{P}(\Omega)$, l'ensemble des parties de $\Omega$ : $A \in \mathcal{P}(\Omega)$.
- On dira qu'un évènement $A$ est réalisé si et seulement si le résultat $\omega$ de l'expérience appartient à $A$ : $\omega \in A$.

## [ch2-s7] Vocabulaire des probabilités

**Exemple**

- Expérience aléatoire : Jeter un dé et relever le nombre qui est sur sa face supérieure.
- Univers : $\Omega = \{1, 2, 3, 4, 5, 6\}$.
- Soit $A = \{2\}$, $A \subset \Omega$ est appelé un événement simple.
- Soit $B = \{\text{" le nombre obtenu est pair "}\}$ est appelé un événement composé.
- Soit $\omega \in \Omega = \{1, 2, 3, 4, 5, 6\}$. $\omega$ est appelé une réalisation ou une "épreuve".
- On a
$$A \text{ est réalisé} \iff \omega_A \in \{2\}, \qquad B \text{ est réalisé} \iff \omega_B \in \{2, 4, 6\}.$$

## [ch2-s8] Vocabulaire des probabilités

**Proposition : Opérations sur les événements**

- $A = \Omega$ : Événement certain ; l'espace univers $\Omega$ est l'événement qui est toujours réalisé.
- $A = \emptyset$ : Événement impossible ; l'ensemble vide $\emptyset$ est l'événement qui n'est jamais réalisé.
- $\overline{A} = \Omega \setminus A$ : Événement contraire ; se réalise si et seulement si $A$ n'est pas réalisé.
- $A \cap B$ : Réalisation simultanée de deux événements.
- $A \cap B = \emptyset$ : Événements incompatibles ; la réalisation simultanée des événements $A$ et $B$ est impossible.
- $A \cup B$ : Réalisation d'un événement au moins.
- $A \setminus B = A \cap \overline{B} = A \setminus (A \cap B)$ : Cet événement est caractérisé par la réalisation de $A$ et la non réalisation de $B$.
- $A \subset B$ : i.e. dans tous les cas où $A$ est réalisé, $B$ est aussi réalisé.

(Sur la diapositive : « dans tout les cas où B est réalisé A est aussi réalisé ».)

## [ch2-s9] Vocabulaire des probabilités

Le tableau suivant cite quelques exemples de vocabulaire :

| notations | vocabulaire ensembliste | vocabulaire probabiliste |
| --- | --- | --- |
| $\Omega$ | ensemble plein | espace des épreuves (événement certain) |
| $\emptyset$ | ensemble vide | événement impossible |
| $\omega$ | élément de $\Omega$ | événement élémentaire |
| $A$ | sous-ensemble de $\Omega$ | événement |
| $\omega \in A$ | $\omega$ appartient à $A$ | $\omega$ réalise $A$ |
| $A \subset B$ | $A$ inclus dans $B$ | $A$ implique $B$ |
| $A \cup B$ | réunion de $A$ et $B$ | $A$ ou $B$ |
| $A \cap B$ | intersection de $A$ et $B$ | $A$ et $B$ |
| $A^c$ ou $\overline{A}$ | complémentaire de $A$ | événement contraire de $A$ |
| $A \cap B = \emptyset$ | $A$ et $B$ disjoints | $A$ et $B$ incompatibles |

## [ch2-s10] Exemple

**Exemple**

Soit $\Omega$ un univers et soient $A$, $B$, $C$ trois événements de $\Omega$. Traduire en termes ensemblistes (en utilisant uniquement les symboles d'union, d'intersection et de passage au complémentaire, ainsi que $A$, $B$ et $C$) les événements suivants :

1. Seul $A$ se réalise ;
2. $A$ et $B$ se réalisent, mais pas $C$ ;
3. les trois événements se réalisent ;
4. au moins l'un des trois événements se réalise ;
5. au moins deux des trois événements se réalisent ;
6. aucun ne se réalise ;
7. au plus l'un des trois se réalise ;
8. exactement deux des trois se réalisent.

## [ch2-s11] Exemple

1. Seul $A$ se réalise : $A \cap \overline{B} \cap \overline{C}$ ;
2. $A$ et $B$ se réalisent, mais pas $C$ : $(A \cap B) \setminus C = (A \cap B) \cap \overline{C}$ ;
3. les trois événements se réalisent : $A \cap B \cap C$ ;
4. au moins l'un des trois événements se réalise : $A \cup B \cup C$ ;
5. au moins deux des trois événements se réalisent : $(A \cap B) \cup (A \cap C) \cup (B \cap C)$ ; on pourrait être tenté de rajouter la réunion avec $A \cap B \cap C$, mais c'est inutile puisque $A \cap B \cap C$ est inclus dans $A \cap B$.
6. aucun ne se réalise : $\overline{A} \cap \overline{B} \cap \overline{C}$ ;
7. au plus l'un des trois se réalise : c'est le contraire de "au moins deux se réalisent", donc
$$\overline{(A \cap B) \cup (A \cap C) \cup (B \cap C)} ;$$
8. exactement deux des trois se réalisent : on peut le reformuler en "au moins deux se réalisent, mais pas trois", d'où
$$\big((A \cap B) \cup (A \cap C) \cup (B \cap C)\big) \cap \overline{A \cap B \cap C}.$$

## [ch2-s12] Problème

- On arrive au point essentiel de définir la probabilité d'un événement $A$ ($A \subset \Omega$), qui doit mesurer la chance que l'événement $A$ a de se réaliser lorsqu'on effectue une expérience.
- La complexité de la définition dépend de celle de $\Omega$ : $\Omega$ fini ; $\Omega$ infini dénombrable ou $\Omega$ infini non dénombrable.

## [ch2-s13] Tribus

**Définition : Tribus**

Soient $\Omega$ un ensemble et $\mathcal{P}(\Omega)$ l'ensemble des parties de $\Omega$. On appelle tribu de $\Omega$ un sous-ensemble $T \subset \mathcal{P}(\Omega)$ vérifiant les conditions suivantes :

1. $\Omega \in T$,
2. $\emptyset \in T$,
3. $A \in T \Rightarrow \overline{A} \in T$,
4. $(A_i)_{i \in I} \subset T \Rightarrow \bigcup_{i \in I} A_i \in T$, $I \subset \mathbb{N}$.

Les éléments d'une tribu $T$ de $\Omega$ sont donc des sous-ensembles de $\Omega$. La troisième condition précise que si un sous-ensemble est dans la tribu $T$, son complémentaire également. Un cas particulier de la condition (4) est de dire que si deux sous-ensembles $A$ et $B$ sont dans la tribu $T$, alors leur réunion $A \cup B$ est aussi dans $T$.

## [ch2-s14] Tribus

**Exemple :**

1. Soit $\Omega$ un ensemble. Alors $T = \mathcal{P}(\Omega)$ est une tribu de $\Omega$.
2. Soit $\Omega$ un ensemble. Alors $T = \{\Omega, \emptyset\}$ est une tribu de $\Omega$. C'est la plus petite tribu que l'on puisse construire sur $\Omega$. Elle est souvent appelée la tribu triviale.
3. Soit $\Omega = \{a, b, c\}$ un ensemble à trois éléments. Considérons le sous-ensemble de $\mathcal{P}(\Omega)$
$$T = \{\Omega, \emptyset, \{a\}, \{b, c\}\}.$$
Alors $T$ vérifie les conditions pour être une tribu de $\Omega$.

## [ch2-s15] Espace probabilisable

**Définition :**

Un espace probabilisable est un couple $(\Omega, T)$ où $\Omega$ est un ensemble, $T$ une tribu sur $\Omega$.

- $\Omega$ est appelé l'espace des épreuves.
- Les éléments de la tribu $T$ sont les événements.
- Un élément $\omega \in \Omega$ est appelé résultat. Si $\omega \in \Omega$ est un élément d'un événement $A \in T$, on dit que $A$ est réalisé.

**Exemple :**

L'espace $(\Omega, \mathcal{P}(\Omega))$ est un espace probabilisable.

## [ch2-s16] Espace probabilisable

**Exemple :**

Considérons l'ensemble à deux éléments
$$\Omega = \{p, f\}$$

- Cet espace des épreuves peut, par exemple, correspondre aux résultats d'un lancer d'une pièce de monnaie.
- Prenons $T = \mathcal{P}(\Omega) = \{\{p, f\}, \emptyset, \{p\}, \{f\}\}$.
- Considérons le résultat $p$. Alors les événements suivants sont réalisés : $\Omega$, $\{p\}$.

## [ch2-s17] Définition et propriétés d'une Probabilité

**Définition**

Soit $(\Omega, T)$ un espace probabilisable. Une application
$$P : T \mapsto [0, 1]$$
est appelée une probabilité sur cet espace si

1. $P(\Omega) = 1$ et $P(\emptyset) = 0$,
2. $0 \le P(A) \le 1$, pour tout événement $A \subset \Omega$,
3. Pour toute famille finie ou dénombrable $(A_i)_{i \in I}$ d'événements deux-à-deux disjoints ($A_i \cap A_j = \emptyset$ pour $i \neq j$) on a :
$$P\Big(\bigcup_{i \in I} A_i\Big) = \sum_{i \in I} P(A_i).$$

## [ch2-s18] Définition et propriétés d'une Probabilité

**Propriété :**

Soit $P$ une probabilité sur l'espace $(\Omega, T)$. Alors

1. Pour tout $A \in T$, $P(A) = \sum_{\omega \in A} P(\omega)$
2. Pour tout $A \in T$, $P(\overline{A}) = 1 - P(A)$
3. Pour tout $A, B \in T$, $P(A \setminus B) = P(A) - P(B)$,
4. Pour tout $A, B \in T$, si $A \subset B$, alors $P(A) \le P(B)$ ;
5. Pour tout $A, B \in T$, $P(A \cup B) = P(A) + P(B) - P(A \cap B)$.

## [ch2-s19] Définition et propriétés d'une Probabilité

**Exemple :**

Soit $\Omega = \{p, f\}$, on considère la tribu $T = \mathcal{P}(\Omega)$. L'application
$$\mathcal{P}(\Omega) \mapsto [0, 1]$$
définie par
$$\begin{cases} P(\{p\}) = \frac{1}{2}, \\ P(\{f\}) = \frac{1}{2}, \\ P(\Omega) = 1, \\ P(\emptyset) = 0. \end{cases}$$
est une probabilité sur cet espace.

## [ch2-s20] Définition et propriétés d'une Probabilité

**Exemple :**

Soit $\Omega = \{pp, pf, fp, ff\}$. On considère la tribu $T = \mathcal{P}(\Omega)$ et l'application $P$ définie à partir de
$$P(\{pp\}) = P(\{pf\}) = P(\{fp\}) = P(\{ff\}) = \frac{1}{4}$$

1. L'application $P$ est-elle une probabilité ?
2. Soit $A$ l'événement d'avoir au moins pile dans deux lancers d'une pièce. Calculer $P(A)$.

Solution :

1. L'application $P$ s'étend en une probabilité.
2. On a $A = \{pp, pf, fp\}$, donc
$$P(A) = \frac{1}{4} + \frac{1}{4} + \frac{1}{4} = \frac{3}{4}$$

## [ch2-s21] Définition et propriétés d'une Probabilité

**Définition**

On appelle espace probabilisé un triplet $(\Omega, T, P)$ où $(\Omega, T)$ est un espace probabilisable et $P$ une probabilité sur $(\Omega, T)$.

**Définition : Evénements négligeables**

Soit $(\Omega, T, P)$ un espace probabilisé. Un événement $A \in T$ est dit négligeable si sa probabilité est nulle :
$$P(A) = 0.$$

## [ch2-s22] Équiprobabilité

**Définition : Équiprobabilité**

On dit qu'il y a équiprobabilité lorsque $\Omega$ est fini, de cardinal $n$, et tous les événements simples sont de même probabilité c'est à dire qu'ils ont la même chance de se réaliser (équiprobables). Dans ce cas :
$$P(\{\omega\}) = \frac{1}{n} = \frac{1}{\operatorname{Card}(\Omega)}, \quad \forall \omega \in \Omega$$
où $\operatorname{Card}(\Omega)$ est le nombre d'éléments de $\Omega$. La probabilité $P$ sur $\Omega$ est dite uniforme. Si les événements simples sont équiprobables, la probabilité de tout événement $A$ est donnée par :
$$P(A) = \frac{\operatorname{Card}(A)}{\operatorname{Card}(\Omega)} = \frac{\text{Nombre de cas favorables à } A}{\text{Nombre de cas possibles}}.$$

## [ch2-s23] Équiprobabilité

**Exemple :**

On jette deux fois une pièce de monnaie.

- Quelle est la probabilité d'avoir deux fois face ?
- Quelle est la probabilité d'avoir pile et face ?

## [ch2-s24] Indépendance

**Définition (Evénements indépendants)**

Soit $(\Omega, T, P)$ un espace probabilisé. Deux événements $A, B \in T$ sont dits indépendants si
$$P(A \cap B) = P(A)P(B).$$

Cette notion d'indépendance est fondamentale pour la suite. Elle ne concerne que deux événements. Pour trois (ou plus) événements, nous avons la définition suivante.

## [ch2-s25] Indépendance

**Définition**

Soit $(\Omega, T, P)$ un espace probabilisé. Un ensemble d'événements $A_1, A_2, \dots, A_n \in T$ est dit totalement indépendant si pour tout sous-ensemble $I \subset \{1, 2, \dots, n\}$
$$P\Big(\bigcap_{i \in I} A_i\Big) = \prod_{i \in I} P(A_i),$$

Les événements sont deux à deux indépendants si pour tous indices $i, j$ ($i \neq j$),
$$P(A_i \cap A_j) = P(A_i)P(A_j).$$

## [ch2-s26] Indépendance

**Exemple :**

On considère l'expérience relative à un lancer de deux dés. On considère les événements

- $A = \{\text{la somme des dés vaut } 7\}$
- $B = \{\text{le premier dé affiche } 4\}$
- $C = \{\text{le second dé affiche } 3\}$

Calculer $P(A)$, $P(B)$, $P(C)$, $P(A \cap B)$, $P(A \cap C)$, $P(B \cap C)$ et $P(A \mid B \cap C)$.

$A$, $B$ et $C$ sont-ils indépendants ?

## [ch2-s27] Indépendance

**Théorème (Critère d'indépendance)**

Deux événements $A$ et $B$ sont indépendants si et seulement si $P(A \cap B) = P(A)P(B)$.

**Théorème**

Si $A$ et $B$ sont des événements indépendants, alors :

- $A$ et $\overline{B}$ sont des événements indépendants ;
- $\overline{A}$ et $B$ sont des événements indépendants ;
- $\overline{A}$ et $\overline{B}$ sont des événements indépendants.

## [ch2-s28] Indépendance

**Exemple :**

Une urne contient 12 boules numérotées de 1 à 12. On en tire une au hasard, et on considère les événements A = "tirage d'un nombre pair", B = "tirage d'un multiple de 3". Les événements A et B sont-ils indépendants ?

On a :
$$A = \{2, 4, 6, 8, 10, 12\} \text{ et } B = \{3, 6, 9, 12\}, \qquad A \cap B = \{6, 12\}.$$

On a donc $P(A) = 1/2$, $P(B) = 1/3$ et $P(A \cap B) = 1/6 = P(A)P(B)$. Les événements A et B sont indépendants.

## [ch2-s29] Probabilités conditionnelles

**Définition (Probabilités conditionnelles)**

Soient $(\Omega, T, P)$ un espace probabilisé et $A, B \in T$ deux événements tels que $P(B) \neq 0$. On appelle probabilité conditionnelle de l'événement $A$ sachant $B$ le rapport
$$P(A \mid B) = \frac{P(A \cap B)}{P(B)}$$

- La probabilité conditionnelle de $A$ sachant l'événement total $\Omega$ est égale à $P(A)$.
- De même si $B$ est un événement tel que $B \subset A$, alors $A \cap B = B$ et $P(A \mid B) = 1$.

## [ch2-s30] Probabilités conditionnelles - Vocabulaire de probabilité conditionnelle

Si $A$ et $B$ sont tels que $P(A) > 0$, $P(B) > 0$ on peut écrire :
$$P(A \mid B) = \frac{P(A \cap B)}{P(B)} \implies P(A \cap B) = P(A \mid B) \cdot P(B).$$
De même :
$$P(B \mid A) = \frac{P(A \cap B)}{P(A)} \implies P(A \cap B) = P(B \mid A) \cdot P(A).$$

- $A$ : l'événement dont on cherche à prévoir la probabilité.
- $B$ : l'élément additionnel qui aide à prévoir la probabilité de $A$.
- $P(A)$ : c'est la probabilité a priori.
- $P(A \mid B)$ : probabilité a posteriori de $A$ connaissant $B$.
- $P(B)$ : à calculer par la formule des probabilités totales.
- $P(B \mid A)$ : fiabilité informationnelle de $B$ par rapport à $A$.

## [ch2-s31] Probabilités conditionnelles

**Exemple :**

On tire au hasard une carte parmi 10 (numérotées de 1 à 10). Soit $S$ l'événement "le numéro tiré est multiple de 3 à condition qu'il soit supérieur ou égal à 7".

Calculer $P(S)$.

## [ch2-s32] Probabilités conditionnelles

- Soit $\Omega$ l'ensemble de toutes les éventualités possibles, c'est l'ensemble $\Omega = \{1, 2, \dots, 10\}$, son cardinal est 10.
- $E$ l'événement : "le numéro tiré est multiple de 3" : $E = \{3, 6, 9\}$ donc $\operatorname{Card}(E) = 3$ et $P(E) = \frac{3}{10}$.
- $F$ l'événement "le numéro tiré est supérieur ou égal à 7" : $F = \{7, 8, 9, 10\}$ donc $\operatorname{Card}(F) = 4$ et $P(F) = \frac{4}{10}$.
- $S$ l'événement "le numéro tiré est multiple de 3 à condition qu'il soit supérieur ou égal à 7" : comme $E \cap F = \{9\}$, donc $P(E \cap F) = \frac{1}{10}$.

Si on cherche la probabilité conditionnelle
$$P(E \mid F) = \frac{P(E \cap F)}{P(F)} = \frac{\frac{1}{10}}{\frac{4}{10}} = \frac{1}{4}$$

## [ch2-s33] Probabilités conditionnelles

**Exemple :**

Une urne contient 10 boules noires et 15 boules blanches. On effectue deux tirages successifs sans remettre la première boule tirée dans l'urne (tirage sans remise). Quelle est la probabilité d'obtenir une boule noire au premier tirage et une boule blanche au deuxième tirage ?

## [ch2-s34] Probabilités conditionnelles

- On a $\operatorname{Card}(\Omega) = 25$.
- $A$ : l'événement "Obtenir une boule noire au premier tirage" : $\operatorname{Card}(A) = 10$ et $P(A) = \frac{10}{25}$.
- $B$ : l'événement "Obtenir une boule blanche au deuxième tirage" : $\operatorname{Card}(B) = 15$ et $P(B \mid A) = \frac{15}{24}$.
- $C$ : l'événement "Obtenir une boule noire au premier tirage et une boule blanche au deuxième tirage" : $C = A \cap B \implies P(C) = P(A \cap B)$.

$$P(B \mid A) = \frac{P(B \cap A)}{P(A)} \implies P(B \cap A) = P(B \mid A)P(A) = \frac{15}{24} \cdot \frac{10}{25} = \frac{1}{4}$$

## [ch2-s35] Probabilités conditionnelles

**Remarque**

1. L'événement contraire de $A \mid B$ est $\overline{A} \mid B$.
2. Cas particulier : si $A \subset B$ alors $P(A) \le P(B)$ et $P(A \cap B) = P(A)$ d'où
$$P(A \mid B) = \frac{P(A \cap B)}{P(B)} = \frac{P(A)}{P(B)}.$$

## [ch2-s36] Formule de Bayes

**Théorème (Le théorème de Bayes)**

Soient $(\Omega, T, P)$ un espace probabilisé et $A, B \in T$ deux événements tels que $P(A) \neq 0$ et $P(B) \neq 0$. Alors
$$P(A \mid B) = \frac{P(B \mid A)P(A)}{P(B)} = \frac{P(B \mid A)P(A)}{P(B \mid A)P(A) + P(B \mid \overline{A})P(\overline{A})}.$$

Ce résultat se généralise de la façon suivante.

## [ch2-s37] Formule de Bayes

**Théorème (Le théorème de Bayes généralisé)**

Soient $(\Omega, T, P)$ un espace probabilisé et $\{A_1, \dots, A_k\}$ une partition de $\Omega$ telle que chaque $A_i \in T$, $i = 1, \dots, k$, et $P(A_i) \neq 0$. Alors, pour tout événement $B$ de $T$ on a :
$$P(A_i \mid B) = \frac{P(B \mid A_i)P(A_i)}{\sum_{j=1}^{k} P(B \mid A_j)P(A_j)}, \quad \text{pour } i = 1, 2, \dots, k$$

## [ch2-s38] Formule de Bayes

**Exemple**

Chez une banque 20% des employés ont un diplôme en Finance ; parmi ceux-ci, 70% ont des postes de cadre. Toutefois, parmi ceux qui n'ont pas de diplôme en finance, 15% occupent un poste de cadre. Si un cadre de cette banque est sélectionné au hasard, quelle est la probabilité qu'il soit un diplômé de finance ?

## [ch2-s39] Formule de Bayes

Les employés sont divisés en deux catégories disjointes :

- $B_1$ : employé ayant un diplôme en finance : $P(B_1) = 0.2$
- $B_2$ : employé n'ayant pas de diplôme en finance : $P(B_2) = 1 - P(B_1) = 0.8$

Notons par $A$ l'événement « l'employé choisi est un cadre ». On sait que : $P(A \mid B_1) = 0.7$, $P(A \mid B_2) = 0.15$.

On cherche à déterminer, pour un événement observé "l'employé choisi est un cadre", la probabilité d'une cause donnée "l'employé diplômé en finance" : $P(B_1 \mid A)$ = P(l'employé soit diplômé en finance sachant qu'il est cadre).

Par la formule de Bayes, on a
$$P(B_1 \mid A) = \frac{P(A \mid B_1)P(B_1)}{P(A \mid B_1)P(B_1) + P(A \mid B_2)P(B_2)} = \frac{0.2 \times 0.7}{0.2 \times 0.7 + 0.8 \times 0.15} = 0.5384$$

## [ch2-s40] Formule de Bayes

**Exemple :**

Soient deux cages remplies de lapins. La première $C_1$ contient dix (10) lapins gris et trente (30) blancs ; la seconde $C_2$ contient vingt (20) de chaque. On tire sans préférence particulière une des deux cages au hasard et dans cette cage, on tire un lapin au hasard. Le lapin est blanc. Quelle est la probabilité qu'on ait tiré ce lapin de la première cage ?

## [ch2-s41] Formule de Bayes

- Soit $C_1$ l'événement "On tire dans la première cage" et $C_2$ l'événement "On tire dans la seconde cage".
- Comme on tire sans préférence particulière : $P(C_1) = P(C_2)$, de plus $P(C_1) = P(C_2) = \frac{1}{2}$.
- Notons $B$ l'information donnée "On tire un lapin blanc". On a
  - la probabilité de $B$ sachant $C_1$ vaut : $P(B \mid C_1) = \frac{P(B \cap C_1)}{P(C_1)} = \frac{30}{40} = 0.75$
  - la probabilité de $B$ sachant $C_2$ vaut : $P(B \mid C_2) = \frac{P(B \cap C_2)}{P(C_2)} = \frac{20}{40} = 0.5$

On veut calculer la probabilité de $C_1$ sachant $B$. La formule de Bayes nous donne donc,
$$P(C_1 \mid B) = \frac{P(B \mid C_1)P(C_1)}{P(B \mid C_1)P(C_1) + P(B \mid C_2)P(C_2)} = 0.6$$
