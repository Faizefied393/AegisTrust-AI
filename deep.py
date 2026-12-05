"""Optional transformer experiment on the same dataset partitions."""

import json
from pathlib import Path

import mlflow
from datasets import Dataset
from sklearn.metrics import classification_report
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments,
    DataCollatorWithPadding,
)
from train import shared_partitions

train,val,test = shared_partitions()
name='distilbert/distilbert-base-uncased'
tokenizer=AutoTokenizer.from_pretrained(name)
def encode(rows):
    ds=Dataset.from_dict({'text':[r[0] for r in rows],'label':[r[1] for r in rows]})
    return ds.map(lambda b:tokenizer(b['text'], truncation=True,max_length=256),batched=True)
trainer=Trainer(model=AutoModelForSequenceClassification.from_pretrained(name,num_labels=2),args=TrainingArguments(output_dir='models/checkpoints',num_train_epochs=3,per_device_train_batch_size=8,report_to='none',seed=42),train_dataset=encode(train),eval_dataset=encode(val),data_collator=DataCollatorWithPadding(tokenizer))
trainer.train()
pred=trainer.predict(encode(test))
trainer.save_model('models/distilbert')
tokenizer.save_pretrained('models/distilbert')
Path('reports').mkdir(exist_ok=True)
Path('reports/transformer.json').write_text(json.dumps(classification_report(pred.label_ids,pred.predictions.argmax(-1),output_dict=True,zero_division=0),indent=2))

with mlflow.start_run(run_name="DistilBERT"):
    mlflow.log_metric("positive_f1", classification_report(pred.label_ids,pred.predictions.argmax(-1),output_dict=True,zero_division=0)["1"]["f1-score"])
    mlflow.log_artifact("reports/transformer.json")
