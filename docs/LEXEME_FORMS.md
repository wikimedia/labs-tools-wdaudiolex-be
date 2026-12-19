# Wikidata Lexeme Forms

A Wikidata lexeme can have several forms. These forms represent different grammatical variations of the same word and belong to one lexeme. They are not separate lexemes.

For example, the English verb [be (L1883)](https://www.wikidata.org/wiki/Lexeme:L1883) has several forms:

| Form ID | Representation | Grammatical features |
| --- | --- | --- |
| L1883-F1 | be | Infinitive |
| L1883-F2 | am | First person, singular, present indicative |
| L1883-F3 | are | Plural, present indicative |

All three forms belong to Lexeme:L1883, even though their written representations differ.

## Pronunciation audio on forms

Pronunciation audio is added using [Wikidata property P443](https://www.wikidata.org/wiki/Property:P443). The statement belongs to an individual form, not automatically to every form under the lexeme.

For example, adding a recording to L1883-F2 adds it to **am**. It does not change the pronunciation statements on L1883-F1 (**be**) or L1883-F3 (**are**).

Each form has its own identifier and statements. This distinction matters when matching recordings to Wikidata.

## Selecting a form in WDAudioLex

When a contributor selects a form for a pronunciation recording, the save operation must identify that specific form ID.

For example, selecting **am** means saving the recording to `L1883-F2`, not simply to the parent lexeme `L1883`.

Only the selected form should be updated. Other forms belonging to the same lexeme must remain unchanged.

## When a form is also the lemma of another lexeme

A form can have the same written representation as the lemma of a different lexeme. This does not make the form IDs interchangeable.

For example, `L1883-F8` represents **being**, a form of the lexeme [L1883](https://www.wikidata.org/wiki/Lexeme:L1883).

However, **being** is also represented by its own lexeme, [L20919](https://www.wikidata.org/wiki/Lexeme:L20919), which has its own forms:

| Form ID | Representation |
| --- | --- |
| L20919-F1 | being |
| L20919-F2 | beings |

Although `L1883-F8` and `L20919-F1` share the representation **being**, they are different Wikidata entities with different identifiers and relationships.

When working with pronunciation recordings or matching forms, always use the specific form ID returned by Wikidata. Do not substitute one form ID for another just because their representations are identical.

## References

- [Wikidata Lexeme:L1883 – be](https://www.wikidata.org/wiki/Lexeme:L1883)
- [Wikidata: Lexicographical data documentation](https://www.wikidata.org/wiki/Wikidata:Lexicographical_data/Documentation)
- [Wikidata Property:P443 – pronunciation audio](https://www.wikidata.org/wiki/Property:P443)
