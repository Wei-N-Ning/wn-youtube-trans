from typing import Optional

from loguru import logger
from gyoutube.llm.repunct_claude import RepunctClaude
from gyoutube.llm.repunct_ollama import RepunctOllama

from gyoutube.llm.repunct import Repunctor
from gyoutube.llm.summarize import Summarizer
from gyoutube.llm.summarize_ollama import SummarizerOllama


def select_repunctor_by_model(model: str) -> tuple[Optional[Exception], Optional[Repunctor]]:
    logger.info(f'selecting repunctor by model: {model}')
    if model == 'claude':
        ins = RepunctClaude()
    elif model == 'llama37b':
        ins = RepunctOllama('llama3')
    elif model.startswith('gemma'):
        ins = RepunctOllama(model)
    elif model.startswith('phi3'):
        ins = RepunctOllama(model)
    elif model == 'mistral':
        ins = RepunctOllama(model)
    elif model.startswith('deepseek'):
        ins = RepunctOllama(model)
    else:
        return ValueError(f'unsupported repunctor model: {model}'), None
    logger.info(f'selected repunctor model: {ins}')
    return None, ins


def select_summarizer_by_model(model: str) -> tuple[Optional[Exception], Optional[Summarizer]]:
    logger.info(f'selecting summarizer by model: {model}')
    if model.startswith('gemma') or \
            model.startswith('phi3') or \
            model.startswith('mistral') or \
            model.startswith('llama3') or \
            model.startswith('deepseek')\
            :
        ins = SummarizerOllama(model)
    else:
        return ValueError(f'unsupported summarizer model: {model}'), None
    logger.info(f'selected summarizer by model: {ins}')
    return None, ins
