(* A file of the task that the answer leaves unchanged, and the library
   that both configs pre-check. It rests on P/Pin and holds nothing of its
   own, so the constraints its file records are none. The case's config
   lists P/Pin as well, which puts P/Pin's order in the reference graph;
   the config of refuse-unlisted-dependency does not, and that run is
   refused because a pre-checked library rests on a library that is not
   listed. *)

Require Top.P.Pin.
