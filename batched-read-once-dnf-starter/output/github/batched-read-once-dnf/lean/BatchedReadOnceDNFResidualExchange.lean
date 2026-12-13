import Std

namespace BatchedReadOnceDNF

/-- Continuation cost for two independent live-or-eliminated terms. -/
def pairContinuation (u v alphaD alphaC alphaBoth beta : Rat) : Rat :=
  u * v * alphaBoth + u * (1 - v) * alphaD +
    (1 - u) * v * alphaC + (1 - u) * (1 - v) * beta

/-- Exchanging residual widths leaves the joint-live probability unchanged.
The parameters are the inverse original width factors and residual width
factors, respectively. -/
theorem residual_exchange_difference
    (inverseA inverseB widthC widthD alphaD alphaC alphaBoth beta : Rat) :
    pairContinuation (inverseA * widthD) (inverseB * widthC)
        alphaD alphaC alphaBoth beta -
      pairContinuation (inverseB * widthD) (inverseA * widthC)
        alphaD alphaC alphaBoth beta =
      (inverseA - inverseB) *
        (widthD * (alphaD - beta) - widthC * (alphaC - beta)) := by
  unfold pairContinuation
  grind

/-- The restriction inequality orders the scaled continuation increments. -/
theorem scaled_residual_increment_order
    (widthC widthD restrictionWeight alphaD alphaC beta : Rat)
    (nonnegativeWidth : 0 ≤ widthD)
    (widthRelation : widthC = widthD * restrictionWeight)
    (restrictionBound :
      restrictionWeight * alphaC + (1 - restrictionWeight) * beta ≤ alphaD) :
    widthC * (alphaC - beta) ≤ widthD * (alphaD - beta) := by
  have increment_nonnegative :
      0 ≤ alphaD - (restrictionWeight * alphaC + (1 - restrictionWeight) * beta) := by
    grind
  have result := Rat.mul_nonneg nonnegativeWidth increment_nonnegative
  have scaled_difference :
      widthD * (alphaD - (restrictionWeight * alphaC + (1 - restrictionWeight) * beta)) =
        widthD * (alphaD - beta) - widthC * (alphaC - beta) := by
    rw [widthRelation]
    grind
  rw [scaled_difference] at result
  grind

/-- Moving the smaller residual width to the initially shorter term
does not increase expected continuation cost. -/
theorem residual_exchange_nonincrease
    (inverseA inverseB widthC widthD restrictionWeight alphaD alphaC alphaBoth beta : Rat)
    (inverseOrder : inverseB ≤ inverseA)
    (nonnegativeWidth : 0 ≤ widthD)
    (widthRelation : widthC = widthD * restrictionWeight)
    (restrictionBound :
      restrictionWeight * alphaC + (1 - restrictionWeight) * beta ≤ alphaD) :
    pairContinuation (inverseB * widthD) (inverseA * widthC)
        alphaD alphaC alphaBoth beta ≤
      pairContinuation (inverseA * widthD) (inverseB * widthC)
        alphaD alphaC alphaBoth beta := by
  have scaledOrder := scaled_residual_increment_order widthC widthD restrictionWeight
    alphaD alphaC beta nonnegativeWidth widthRelation restrictionBound
  have difference_nonnegative : 0 ≤ (inverseA - inverseB) *
      (widthD * (alphaD - beta) - widthC * (alphaC - beta)) :=
    Rat.mul_nonneg (by grind) (by grind)
  have exchange :=
    residual_exchange_difference inverseA inverseB widthC widthD alphaD alphaC alphaBoth beta
  grind

#print axioms residual_exchange_difference
#print axioms scaled_residual_increment_order
#print axioms residual_exchange_nonincrease

end BatchedReadOnceDNF
