# Solve-for wording LoRA experiment

The [training script](../../bengali_math_translator/scripts/train_solve_for_adapter.py)
trained a separate rank-8 LoRA adapter on top of the verified step-100 export
on the laptop CPU. It used AdamW, a learning rate of 0.001, seed 42, and
32 optimizer updates alternating between the two corrected examples.
The step-100 model weights and the private M5 test split were kept out of
this experiment's outputs.

| English input | Step-100 export | Fresh reload with experimental adapter |
| --- | --- | --- |
| Solve the equation for x. | x-এর সমীকরণটি সমাধান করুন। | x এর জন্য সমীকরণটি সমাধান করুন। |
| Solve the equation for y. | y-এর সমীকরণটি সমাধান করুন। | y এর জন্য সমীকরণটি সমাধান করুন। |
| Solve the equation for z. | z-এর সমীকরণটি সমাধান করুন। | z এর জন্য সমীকরণটি সমাধান করুন। |

The two training sentences matched their corrected targets exactly. The
z sentence was unseen during training and uses the same sentence pattern.
This checks the requested wording on a narrow example set. Broader translation
quality will be measured separately in M5.

The private adapter and raw training receipt are saved under
bengali_math_translator/outputs/solve-for-experiment. The live Streamlit
app continues to use the step-100 export and applies the wording rule for these
instructions.
