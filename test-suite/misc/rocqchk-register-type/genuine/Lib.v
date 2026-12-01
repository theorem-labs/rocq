(* rocqchk_register_type.sh, the genuine case: a library that declares its
   own primitive int63 type. Compiled with -noinit, before any int63
   registration is in force, coqc accepts it and stores a Register_type
   action for int63_type naming RegType.Lib.int. Checked after
   Corelib.Numbers.Cyclic.Int63.PrimInt63, which already registered the
   int63 type for its own int, rocqchk's Primred.add_retroknowledge meets
   two registrations of the int63 type for different constants and refuses
   the library with a Primred.IncompatibleDeclarations (IncompatTypes). *)
Primitive int := #int63_type.
