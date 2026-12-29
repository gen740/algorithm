# Recovering a short product from an anonymous signed table

[Whole multiplication](README.md) · [Recovery](recover.py) · [Product construction](characters.py) · [Recorded cases](recovery.txt)

A useful block of width four first turned up when searching a multiplication table for repeated signs. The initial solver found six products using 40 ternary directions. Applying the same small search to wider blocks failed. Here a change of output signs exposes a commutative associative multiplication inside the nonassociative table. Its width 4, 8, 16 and 32 versions take exactly **6, 12, 24 and 48** rational or real products, respectively.

These are local ranks. The full schedules in [finite.py](finite.py) and [tower.py](tower.py) use additional structure. This diagnostic starts from a sparse signed table, with no access to those schedules. The sign normalization, choice of statistics, tests and reduction to character sums are human and coding-assistant design choices. A program finds the origins, subspaces, basis and linear forms. These experiments do not measure a trained model's contribution.

## Removing arbitrary signs on all three axes

The input has one output position and a sign for each pair of inputs. The two input orders and the output order may differ. Start with any row and column. Match the ports using their output labels, generate coordinates by repeatedly extending the span of the first unused label, then test every position against XOR. If this succeeds, write the signs as $s(i,j)$ in those temporary coordinates. Denote XOR by $+$.

For each possible pair of origins $a,b$, compute

$$ t(i,j)=s(a+i,b+j)s(a+i,b)s(a,b+j)s(a,b). $$

An arbitrary sign on either input cancels in pairs. If the output changes by a sign function $C$, the surviving factor is $q(i)q(j)q(i+j)$ with $q(i)=C(a+b+i)C(a+b)$. This is precisely the common sign change tolerated by the next stage. The older rule required a unique all-positive row and column.

We prune by $t(i,i)=-1$ for nonzero $i$, and $t(i,j)=-t(j,i)=t(j,i+j)$ for distinct nonzero $i,j$. The signs from $q$ preserve these tests. This is a restriction on proposed origins. Failure to find one is inconclusive about other families.

## Where to split

For each nonzero $v$, compare $(xy)v$ with $x(yv)$ by tabulating

$$ A_v(i,j)=t(i,j)t(i+j,v)t(j,v)t(i,j+v). $$

Count the distinct rows and distinct absolute row sums. Try thresholds on both statistics to produce complementary XOR-closed subsets $H,K$. At size 16 the threshold rule returns no split. In that case we enumerate all complementary pairs and keep the lowest description cost. Write each index uniquely as $x+u$ with $x$ in $K$ and $u$ in $H$. Change basis by the sign $t(x,u)$. After removing the overall block sign $t(x,y)$, group identical sign tables on $H$:

$$ p_{xy}(u,v) = t(x+u,y+v)t(x,y)t(x,u)t(y,v)t(x+y,u+v). $$

The only term left from $q$ is $q(u)q(v)q(u+v)$, common to every block. The score in [recovery.txt](recovery.txt) is $c|H|^2 + |K|^2(1+\lceil\log_2 c\rceil)$ for $c$ distinct patterns. It omits coordinate maps and is a description heuristic. The most frequent pattern goes to the next stage.

## A certificate of the local minimum

For that pattern $p$, rescale each output by $p(0,u+v)$, giving $z(u,v)=p(u,v)p(0,u+v)$. This invertible transformation leaves tensor rank unchanged. Test symmetry and the full cocycle identity

$$ z(u,v) z(u+v,w)=z(v,w) z(u,v+w). $$

This makes $e_u e_v=z(u,v)e_{u+v}$ a commutative associative algebra with unit $e_0$. Every basis element squares to a sign times the unit. Commutativity and associativity imply those signs form a character of $H$. If they are all positive the algebra splits into $|H|$ scalar components. Otherwise the kernel has size $m=|H|/2$. Select independent generators of this kernel. Their products give a signed basis for its group algebra. The Walsh characters split the group algebra into $m$ scalar copies. Multiplying this basis by any one element squaring to $-1$ gives the other half, so the full algebra is a product of $m$ copies of $F[i]$ for $F=\mathbb Q$ or $\mathbb R$. This is the familiar [multicomplex splitting](https://arxiv.org/abs/2405.04683). Three products per component suffice by multiplying the real parts, imaginary parts and their sums.

Here is a direct lower bound, also a special case of the [Alder–Strassen bound](https://publications.mfo.de/bitstream/handle/mfo/2766/Report_03_19.pdf#page=4). Put $d=2m$. In any decomposition the left forms span the whole dual space, since a nonzero input cannot annihilate the unit. Pick a subspace $L$ by adjoining left forms one at a time without ever including an entire two-dimensional coordinate dual $D_j$. This can continue until $\dim L=m$. Indeed, if stuck earlier, every remaining form has its image in a one-dimensional image of some $D_j$ in the quotient by $L$. A two-dimensional image cannot be killed by adjoining just one form. At most $m$ lines would then span a quotient of dimension greater than $m$, a contradiction.

Consequently $L^\perp$ projects nontrivially to every component. Over an infinite field it contains an input with no zero component, since a finite union of proper subspaces cannot cover it. Multiplication by this input is invertible on dimension $d$, but at least $m$ of the chosen products vanish. At least $d+m=3m$ products are necessary. This argument uses that each quadratic component is a field. Over the complex numbers the split algebra instead has rank $d$.

## Reproduction and limits

Run `python3 -EBS recover.py > /tmp/recovery.txt` in this directory and compare with `diff -u recovery.txt /tmp/recovery.txt`. All rows are development tests. The input generator shuffles the three port labels separately. The signs come from one common sign function (`sign`), three independent functions (`independent`), or a shuffle of the interior signs preserving the all-positive anchors (`shuffle`).

| Full size | Recovered widths | Lowest full cost when only the largest group is replaced | Width used |
|---:|---|---:|---:|
| 16 | 4, with exhaustive fallback | 196 | 4 |
| 32 | 4 | 604 | 4 |
| 64 | 4, 8 | 1,912 | 8 |
| 128 | 4, 8, 16 | 5,464 | 8 |
| 256 | 4, 8, 16, 32 | 16,816 | 16 |

The original positive anchors failed in all 14 independently signed examples. Four pairs of origins survived in each. All four gave the same reported statistics. All five shuffled controls failed the origin tests. The 14 examples comprise four seeds each for sizes 16, 32 and 64 and one each for 128 and 256. They share an algebraic family and do not count as 14 independent tasks.

The checker expands every coefficient in the local identity, undoes each sign and position change for every input pair, and tests the resulting executable multiplication on a pair of integer vectors per case. Each block of width $d$ replaced in the original table saves $d^2-3d/2$ products. Other blocks are left as individual products. For instance, at size 256, 210 width-16 blocks save 48,720 products out of 65,536. The resulting 16,816 still exceeds the uniform algorithm's 4,582. Local optimality alone does not minimize the cost of the whole calculation.
