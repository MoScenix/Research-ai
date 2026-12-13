import Std

namespace BatchedReadOnceDNF.Last

variable {Term : Type} {Bit : Term → Type}

def holds (x : (i : Term) → Bit i → Bool) : Prop :=
  ∃ i, ∀ b, x i b = true

def agrees (read : (i : Term) → Bit i → Prop)
    (x y : (i : Term) → Bit i → Bool) : Prop :=
  ∀ i b, read i b → x i b = y i b

def live (seen : (i : Term) → Bit i → Prop)
    (x : (i : Term) → Bit i → Bool) (i : Term) : Prop :=
  ∀ b, seen i b → x i b = true

/-- After the observed history, equal last-batch answers must force
equal outputs. A true certificate would make the batch unnecessary. -/
theorem last_batch_iff
    (seen batch : (i : Term) → Bit i → Prop)
    (x : (i : Term) → Bit i → Bool)
    (noTrue : ¬ ∃ i, ∀ b, seen i b ∧ x i b = true) :
    (∀ y z, agrees seen x y → agrees seen x z → agrees batch y z →
      (holds y ↔ holds z)) ↔
    (∀ i, live seen x i → ∀ b, ¬ seen i b → batch i b) := by
  classical
  constructor
  · intro determined i alive b unseen
    apply Classical.byContradiction
    intro missed
    let base := fun j a => if seen j a then x j a else false
    let y := fun j a => if j = i then true else base j a
    let z := fun j a =>
      if j = i then (if seen j a ∨ batch j a then true else false)
      else base j a
    have hy : agrees seen x y := by
      intro j a h
      by_cases same : j = i
      · subst j
        simp [y, alive a h]
      · simp [y, base, same, h]
    have hz : agrees seen x z := by
      intro j a h
      by_cases same : j = i
      · subst j
        simp [z, h, alive a h]
      · simp [z, base, same, h]
    have hbatch : agrees batch y z := by
      intro j a h
      simp [y, z, h]
    have valid : holds y := ⟨i, fun a => by simp [y]⟩
    obtain ⟨j, all⟩ := (determined y z hy hz hbatch).mp valid
    by_cases same : j = i
    · subst j
      have hb := all b
      simp [z, unseen, missed] at hb
    · apply noTrue
      refine ⟨j, fun a => ?_⟩
      have ha := all a
      by_cases h : seen j a <;> simp_all [z, base]
  · intro required y z hy hz same
    have transfer : ∀ u v, agrees seen x u → agrees seen x v →
        agrees batch u v → holds u → holds v := by
      intro u v hu hv equal h
      obtain ⟨i, full⟩ := h
      have alive : live seen x i := fun a ha => (hu i a ha).trans (full a)
      refine ⟨i, fun a => ?_⟩
      by_cases h : seen i a
      · exact (hv i a h).symm.trans (alive a h)
      · exact (equal i a (required i alive a h)).symm.trans (full a)
    exact ⟨transfer y z hy hz same,
      transfer z y hz hy (fun i a h => (same i a h).symm)⟩

#print axioms last_batch_iff

end BatchedReadOnceDNF.Last
