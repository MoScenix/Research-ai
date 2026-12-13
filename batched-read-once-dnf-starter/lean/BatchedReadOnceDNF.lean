import Std

namespace BatchedReadOnceDNF

variable {Term : Type} {Bit : Term → Type}

def Value (world : (term : Term) → Bit term → Bool) : Prop :=
  ∃ term, ∀ bit, world term bit = true

def Agrees (queried : (term : Term) → Bit term → Prop)
    (world completion : (term : Term) → Bit term → Bool) : Prop :=
  ∀ term bit, queried term bit → completion term bit = world term bit

def HasTrueWitness (queried : (term : Term) → Bit term → Prop)
    (world : (term : Term) → Bit term → Bool) : Prop :=
  ∃ term, ∀ bit, queried term bit ∧ world term bit = true

def HasFalseWitness (queried : (term : Term) → Bit term → Prop)
    (world : (term : Term) → Bit term → Bool) : Prop :=
  ∀ term, ∃ bit, queried term bit ∧ world term bit = false

theorem forces_true_iff {queried : (term : Term) → Bit term → Prop}
    {world : (term : Term) → Bit term → Bool} :
    (∀ completion, Agrees queried world completion → Value completion) ↔
      HasTrueWitness queried world := by
  classical
  constructor
  · intro forces
    let completion := fun term bit => if queried term bit then world term bit else false
    have agreement : Agrees queried world completion := by
      intro term bit read
      simp [completion, read]
    obtain ⟨term, trueTerm⟩ := forces completion agreement
    refine ⟨term, fun bit => ?_⟩
    have observed := trueTerm bit
    by_cases read : queried term bit <;> simp_all [completion]
  · rintro ⟨term, certificate⟩ completion agrees
    exact ⟨term, fun bit => (agrees term bit (certificate bit).1).trans (certificate bit).2⟩

theorem forces_false_iff {queried : (term : Term) → Bit term → Prop}
    {world : (term : Term) → Bit term → Bool} :
    (∀ completion, Agrees queried world completion → ¬ Value completion) ↔
      HasFalseWitness queried world := by
  classical
  constructor
  · intro forces term
    apply Classical.byContradiction
    intro noWitness
    let completion := fun term bit => if queried term bit then world term bit else true
    have agreement : Agrees queried world completion := by
      intro term bit read
      simp [completion, read]
    apply forces completion agreement
    refine ⟨term, fun bit => ?_⟩
    by_cases read : queried term bit
    · cases value : world term bit
      · exact (noWitness ⟨bit, read, value⟩).elim
      · simp [completion, read, value]
    · simp [completion, read]
  · rintro certificate completion agrees ⟨term, trueTerm⟩
    obtain ⟨bit, read, isFalse⟩ := certificate term
    have impossible := (trueTerm bit).symm.trans ((agrees term bit read).trans isFalse)
    cases impossible

/-- With no first-round 1-certificate, every bit of an untouched term is necessary
in the fixed last batch. The agreement predicate ranges over all completions. -/
theorem untouched_term_forces_last_batch
    {first : (term : Term) → Bit term → Prop} {last : (term : Term) → Bit term → Prop}
    {world : (term : Term) → Bit term → Bool} (term : Term)
    (untouched : ∀ bit, ¬ first term bit) (noTrue : ¬ HasTrueWitness first world)
    (correct : ∀ intermediate, Agrees first world intermediate →
      ∀ final, Agrees (fun term bit => first term bit ∨ last term bit) intermediate final →
        (Value intermediate ↔ Value final)) : ∀ bit, last term bit := by
  classical
  intro bit
  apply Classical.byContradiction
  intro unread
  let lower := fun term bit => if first term bit then world term bit else false
  have baseAgrees : Agrees first world lower := by
    intro term bit read
    simp [lower, read]
  have baseFalse : ¬ Value lower := by
    rintro ⟨term, trueTerm⟩
    apply noTrue
    refine ⟨term, fun bit => ?_⟩
    have observed := trueTerm bit
    by_cases read : first term bit <;> simp_all [lower]
  let upper := fun other position => if other = term then true else lower other position
  have upperAgrees : Agrees first world upper := by
    intro other position read
    by_cases same : other = term
    · subst other
      exact (untouched position read).elim
    · simp [upper, same, lower, read]
  let changed := fun other position =>
    if other = term then
      if first other position ∨ last other position then true else false
    else lower other position
  have changedAgrees : Agrees (fun term bit => first term bit ∨ last term bit) upper changed := by
    intro other position read
    by_cases same : other = term <;> simp [changed, upper, same, read]
  have valid : Value upper := ⟨term, by simp [upper]⟩
  obtain ⟨witness, allTrue⟩ := (correct upper upperAgrees changed changedAgrees).mp valid
  by_cases same : witness = term
  · subst witness
    have value := allTrue bit
    simp [changed, untouched bit, unread] at value
  · apply baseFalse
    exact ⟨witness, fun position => by simpa [changed, same] using allTrue position⟩

/-- Discrete chord bound for the likelihood ratio of a partial term observation. -/
theorem dyadic_chord (width queried : Nat) (leWidth : queried ≤ width) :
    width * (2 ^ queried - 1) ≤ queried * (2 ^ width - 1) := by
  induction width with
  | zero => simp
  | succ width ih =>
    by_cases eqWidth : queried = width + 1
    · subst queried
      exact Nat.le_refl _
    by_cases eqZero : queried = 0
    · simp [eqZero]
    have within : queried ≤ width := by omega
    have previous := ih within
    have powBound : 2 ^ queried ≤ 2 ^ width := Nat.pow_le_pow_right (by decide) within
    have positive : 0 < (2 : Nat) ^ width := Nat.pow_pos (by decide)
    have subBound : 2 ^ queried - 1 ≤ 2 ^ width := by omega
    have timesBound : 2 ^ width ≤ queried * 2 ^ width := by
      simpa using Nat.mul_le_mul_right (2 ^ width) (show 1 ≤ queried by omega)
    have addBound := Nat.le_trans subBound timesBound
    calc
      (width + 1) * (2 ^ queried - 1) = width * (2 ^ queried - 1) + (2 ^ queried - 1) := by
        simp [Nat.add_mul]
      _ ≤ queried * (2 ^ width - 1) + queried * 2 ^ width := Nat.add_le_add previous addBound
      _ = queried * (2 ^ (width + 1) - 1) := by
        rw [← Nat.mul_add, Nat.pow_succ]
        congr 1
        omega

#print axioms forces_true_iff
#print axioms forces_false_iff
#print axioms untouched_term_forces_last_batch
#print axioms dyadic_chord

end BatchedReadOnceDNF
