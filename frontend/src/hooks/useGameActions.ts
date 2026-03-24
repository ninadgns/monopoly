"use client";
import { useCallback } from "react";
import type { ClientMessage } from "@/types/ws";

type SendFn = (msg: ClientMessage) => void;

export function useGameActions(send: SendFn) {
  const rollDice = useCallback(() => send({ action: "roll_dice" }), [send]);
  const buyProperty = useCallback(() => send({ action: "buy_property" }), [send]);
  const declineProperty = useCallback(() => send({ action: "decline_property" }), [send]);
  const endTurn = useCallback(() => send({ action: "end_turn" }), [send]);
  const startGame = useCallback(() => send({ action: "start_game" }), [send]);

  const jailDecision = useCallback(
    (choice: "pay_fine" | "use_card" | "roll") => send({ action: "jail_decision", choice }),
    [send]
  );

  const incomeTaxChoice = useCallback(
    (choice: "flat" | "percent") => send({ action: "income_tax_choice", choice }),
    [send]
  );

  const buildHouse = useCallback(
    (position: number, quantity = 1) => send({ action: "build_house", position, quantity }),
    [send]
  );

  const sellHouse = useCallback(
    (position: number, quantity = 1) => send({ action: "sell_house", position, quantity }),
    [send]
  );

  const mortgage = useCallback(
    (position: number) => send({ action: "mortgage", position }),
    [send]
  );

  const unmortgage = useCallback(
    (position: number) => send({ action: "unmortgage", position }),
    [send]
  );

  const auctionBid = useCallback(
    (amount: number) => send({ action: "auction_bid", amount }),
    [send]
  );

  const auctionPass = useCallback(() => send({ action: "auction_pass" }), [send]);

  const proposeTrade = useCallback(
    (params: {
      target_player_id: string;
      offer_cash?: number;
      offer_properties?: number[];
      request_cash?: number;
      request_properties?: number[];
    }) => send({ action: "propose_trade", ...params }),
    [send]
  );

  const acceptTrade = useCallback(
    (trade_id: string) => send({ action: "accept_trade", trade_id }),
    [send]
  );

  const rejectTrade = useCallback(
    (trade_id: string) => send({ action: "reject_trade", trade_id }),
    [send]
  );

  return {
    rollDice, buyProperty, declineProperty, endTurn, startGame,
    jailDecision, incomeTaxChoice, buildHouse, sellHouse, mortgage, unmortgage,
    auctionBid, auctionPass, proposeTrade, acceptTrade, rejectTrade,
  };
}
