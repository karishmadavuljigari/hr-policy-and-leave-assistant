"""Checks that the demo records the spans and attributes it promises (no Jaeger needed)."""

import otel_demo
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter


def test_demo_records_a_parent_span_and_three_children_with_model_attributes():
    exporter = InMemorySpanExporter()
    provider = otel_demo.make_provider(console=True, extra_processors=[SimpleSpanProcessor(exporter)])
    otel_demo.answer_question(provider.get_tracer("test"), request_id="t-1")
    spans = {s.name: s for s in exporter.get_finished_spans()}
    assert set(spans) == {"answer_question", "retrieval", "chat example-model", "tool ticket_lookup"}
    parent = spans["answer_question"]
    for name in ("retrieval", "chat example-model", "tool ticket_lookup"):
        assert spans[name].parent.span_id == parent.context.span_id
    chat = spans["chat example-model"].attributes
    assert chat["gen_ai.operation.name"] == "chat"
    assert chat["gen_ai.usage.input_tokens"] == 812
    assert chat["gen_ai.usage.output_tokens"] == 96


def test_no_prompt_text_in_any_attribute():
    exporter = InMemorySpanExporter()
    provider = otel_demo.make_provider(console=True, extra_processors=[SimpleSpanProcessor(exporter)])
    otel_demo.answer_question(provider.get_tracer("test"), request_id="t-2")
    for span in exporter.get_finished_spans():
        assert not any("prompt" in str(k).lower() for k in span.attributes)
